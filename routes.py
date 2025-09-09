from flask import render_template, flash, redirect, url_for, request, jsonify, send_file
from flask_login import current_user, login_required
from datetime import datetime, timedelta
from sqlalchemy import func, extract, Date, cast, or_, and_
from app import db
from . import study
from ..models import StudySession, ScheduledSession
from .forms import StudySessionForm, ScheduledSessionForm, ScheduledSessionForm2
from io import StringIO
import csv

@study.route('/add', methods=['GET', 'POST'])
@login_required
def add_session():
    form = StudySessionForm()
    if form.validate_on_submit():
        try:
            # Create datetime objects for start and end times
            start_datetime = datetime.combine(form.date.data, form.start_time.data)
            end_datetime = datetime.combine(form.date.data, form.end_time.data)
            
            # If end time is before start time, it means it's the next day
            if end_datetime <= start_datetime:
                end_datetime += timedelta(days=1)
            
            # Calculate duration in hours
            duration = (end_datetime - start_datetime).total_seconds() / 3600
            
            session = StudySession(
                subject=form.subject.data,
                duration=round(duration, 2),
                date=form.date.data,
                start_time=form.start_time.data,
                end_time=form.end_time.data,
                notes=form.notes.data,
                mood=form.mood.data,
                focus_level=form.focus_level.data,
                distractions=form.distractions.data or 0,
                user_id=current_user.id
            )
            
            db.session.add(session)
            db.session.commit()
            flash('Study session added successfully!', 'success')
            return redirect(url_for('study.view_sessions'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred. Please try again.', 'error')
            print(f"Error adding session: {str(e)}")
    
    return render_template('study/add_session.html', title='Add Study Session', form=form)

@study.route('/sessions')
@login_required
def view_sessions():
    page = request.args.get('page', 1, type=int)
    sessions = StudySession.query.filter_by(user_id=current_user.id)\
        .order_by(StudySession.date.desc())\
        .paginate(page=page, per_page=10)
    
    # Get unique subjects for the filter dropdown
    subjects = db.session.query(StudySession.subject)\
        .filter_by(user_id=current_user.id)\
        .distinct()\
        .order_by(StudySession.subject)\
        .all()
    subjects = [s[0] for s in subjects if s[0]]  # Extract subject strings from tuples
    
    # Calculate total study time in hours and average per session
    total_hours = db.session.query(db.func.sum(StudySession.duration))\
        .filter_by(user_id=current_user.id)\
        .scalar() or 0
    
    # Calculate average hours per session
    session_count = sessions.total
    average_hours = total_hours / session_count if session_count > 0 else 0
    
    # Calculate average focus level (1-5 scale) for current user
    avg_focus = db.session.query(db.func.avg(StudySession.focus_level))\
        .filter(StudySession.user_id == current_user.id,
               StudySession.focus_level.isnot(None))\
        .scalar()
    
    # Round to 1 decimal place if we have data, otherwise default to 0
    avg_focus = round(avg_focus, 1) if avg_focus is not None else 0
    
    return render_template('study/sessions.html', 
                         sessions=sessions,
                         subjects=subjects,
                         total_hours=total_hours,
                         total_sessions=session_count,
                         average_hours=average_hours,
                         average_focus=avg_focus)

@study.route('/delete/<int:session_id>', methods=['POST'])
@login_required
def delete_session(session_id):
    session = StudySession.query.get_or_404(session_id)
    if session.user_id != current_user.id:
        flash('You do not have permission to delete this session.', 'danger')
        return redirect(url_for('study.view_sessions'))
    db.session.delete(session)
    db.session.commit()
    flash('Study session deleted successfully!', 'success')
    return redirect(url_for('study.view_sessions'))

@study.route('/export')
@login_required
def export_sessions():
    from flask import make_response
    
    # Get all study sessions for the current user
    sessions = StudySession.query.filter_by(user_id=current_user.id)\
        .order_by(StudySession.date.desc())\
        .all()
    
    # Create CSV in memory
    si = StringIO()
    cw = csv.writer(si)
    
    # Write header
    cw.writerow(['Date', 'Subject', 'Duration (hours)', 'Notes'])
    
    # Write data
    for session in sessions:
        cw.writerow([
            session.date.strftime('%Y-%m-%d'),
            session.subject,
            round(session.duration / 60, 2),
            session.notes or ''
        ])
    
    # Prepare response
    output = si.getvalue()
    si.close()
    
    # Create response with CSV file
    response = make_response(output)
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=study_sessions_{datetime.utcnow().strftime("%Y%m%d")}.csv'
    
    return response

@study.route('/timetable')
@login_required
def timetable():
    # Get scheduled sessions for the current user
    scheduled_sessions = ScheduledSession.query.filter_by(user_id=current_user.id)\
        .order_by(ScheduledSession.start_datetime)\
        .all()
    
    # Group sessions by weekday for easier display
    weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    sessions_by_weekday = {day: [] for day in weekdays}
    
    for session in scheduled_sessions:
        # Get the weekday name (0=Monday, 6=Sunday)
        weekday = session.start_datetime.weekday()
        if 0 <= weekday < 7:  # Ensure valid weekday
            sessions_by_weekday[weekdays[weekday]].append(session)
    
    form = ScheduledSessionForm2()
    return render_template('study/timetable.html', 
                         title='Study Timetable',
                         sessions_by_weekday=sessions_by_weekday,
                         weekdays=weekdays,
                         now=datetime.utcnow(),
                         form=form,
                         timedelta=timedelta)

@study.route('/api/scheduled_sessions/<int:session_id>', methods=['GET'])
@login_required
def get_scheduled_session(session_id):
    session = ScheduledSession.query.filter_by(id=session_id, user_id=current_user.id).first_or_404()
    return jsonify(session.to_dict())

@study.route('/api/scheduled_sessions')
@login_required
def get_scheduled_sessions():
    # Get start and end dates from request or use default range
    start_str = request.args.get('start')
    end_str = request.args.get('end')
    
    query = ScheduledSession.query.filter_by(user_id=current_user.id)
    
    if start_str and end_str:
        try:
            start_date = datetime.fromisoformat(start_str)
            end_date = datetime.fromisoformat(end_str)
            query = query.filter(ScheduledSession.start_datetime <= end_date,
                               ScheduledSession.end_datetime >= start_date)
        except ValueError:
            pass  # Use default query if date parsing fails
    
    sessions = query.all()
    return jsonify([session.to_dict() for session in sessions])

@study.route('/schedule', methods=['GET', 'POST'])
@login_required
def schedule_session():
    form = ScheduledSessionForm2()
    
    if form.validate_on_submit():
        try:
            # Create datetime objects from form data
            start_datetime = datetime.combine(form.start_date.data, form.start_time.data)
            end_datetime = datetime.combine(form.end_date.data, form.end_time.data)
            
            # Ensure end time is after start time
            if end_datetime <= start_datetime:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({
                        'success': False,
                        'message': 'End time must be after start time.'
                    }), 400
                flash('End time must be after start time.', 'error')
                return redirect(url_for('study.timetable'))
            
            # Check for overlapping sessions
            overlapping = ScheduledSession.query.filter(
                ScheduledSession.user_id == current_user.id,
                ScheduledSession.id != request.form.get('session_id', type=int),
                or_(
                    and_(
                        ScheduledSession.start_datetime <= start_datetime,
                        ScheduledSession.end_datetime > start_datetime
                    ),
                    and_(
                        ScheduledSession.start_datetime < end_datetime,
                        ScheduledSession.end_datetime >= end_datetime
                    ),
                    and_(
                        ScheduledSession.start_datetime >= start_datetime,
                        ScheduledSession.end_datetime <= end_datetime
                    )
                )
            ).first()
            
            if overlapping:
                error_msg = 'This time slot overlaps with an existing session'
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({
                        'success': False,
                        'message': error_msg
                    }), 400
                flash(error_msg, 'error')
                return redirect(url_for('study.timetable'))
            else:
                # Create or update scheduled session
                session_id = request.form.get('session_id', type=int)
                if session_id:
                    session = ScheduledSession.query.get_or_404(session_id)
                    if session.user_id != current_user.id:
                        flash('You do not have permission to edit this session.', 'error')
                        return redirect(url_for('study.timetable'))
                else:
                    session = ScheduledSession(user_id=current_user.id)
                
                session.subject = form.subject.data
                session.start_datetime = start_datetime
                session.end_datetime = end_datetime
                session.notes = form.notes.data
                session.color = form.color.data
                
                db.session.add(session)
                db.session.commit()
                
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({
                        'success': True,
                        'message': 'Study session saved successfully!',
                        'session': session.to_dict()
                    }), 200
                
                flash('Study session saved successfully!', 'success')
                return redirect(url_for('study.timetable'))
                
        except Exception as e:
            db.session.rollback()
            error_msg = f'An error occurred while saving the session: {str(e)}'
            print(error_msg)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({
                    'success': False,
                    'message': error_msg
                }), 500
            flash(error_msg, 'error')
            return redirect(url_for('study.timetable'))
    
    # Handle form validation errors for AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' and form.errors:
        return jsonify({
            'success': False,
            'message': 'Form validation failed',
            'errors': form.errors
        }), 400
            
    return render_template('study/schedule_session.html', 
                         title='Schedule Session', 
                         form=form,
                         session_id=request.args.get('session_id'))
@login_required
def create_scheduled_session():
    data = request.get_json()
    try:
        start_datetime = datetime.fromisoformat(data['start'])
        end_datetime = datetime.fromisoformat(data['end'])
        
        session = ScheduledSession(
            subject=data.get('title', 'Study Session'),
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            notes=data.get('extendedProps', {}).get('notes', ''),
            color=data.get('color', '#3b82f6'),
            user_id=current_user.id
        )
        
        db.session.add(session)
        db.session.commit()
        return jsonify(session.to_dict()), 201
    except (KeyError, ValueError) as e:
        return jsonify({'error': 'Invalid data'}), 400

@study.route('/api/schedule/<int:session_id>', methods=['PUT', 'DELETE'])
@login_required
def manage_scheduled_session(session_id):
    session = ScheduledSession.query.get_or_404(session_id)
    
    if session.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    if request.method == 'PUT':
        data = request.get_json()
        try:
            session.start_datetime = datetime.fromisoformat(data['start'])
            session.end_datetime = datetime.fromisoformat(data['end'])
            session.subject = data.get('title', session.subject)
            session.notes = data.get('extendedProps', {}).get('notes', session.notes)
            session.color = data.get('color', session.color)
            
            db.session.commit()
            return jsonify(session.to_dict())
        except (KeyError, ValueError) as e:
            return jsonify({'error': 'Invalid data'}), 400
    
    elif request.method == 'DELETE':
        db.session.delete(session)
        db.session.commit()
        return '', 204

@study.route('/api/weekly_study_data')
@login_required
def weekly_study_data():
    # Get the date 7 days ago
    seven_days_ago = datetime.utcnow().date() - timedelta(days=6)  # 6 days ago + today = 7 days
    
    # Query to get total study time per day for the last 7 days
    daily_study = db.session.query(
        cast(StudySession.date, Date).label('study_date'),
        func.sum(StudySession.duration).label('total_duration')
    ).filter(
        StudySession.user_id == current_user.id,
        cast(StudySession.date, Date) >= seven_days_ago
    ).group_by(
        cast(StudySession.date, Date)
    ).order_by(
        'study_date'
    ).all()
    
    # Create a dictionary with dates as keys and study time in hours as values
    study_data = {}
    current_date = seven_days_ago
    for i in range(7):
        study_data[current_date.strftime('%Y-%m-%d')] = 0
        current_date += timedelta(days=1)
    
    # Update with actual study data
    for date, duration in daily_study:
        study_data[date.strftime('%Y-%m-%d')] = round(duration / 60, 2)  # Convert minutes to hours
    
    # Prepare response data with day names
    days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
    response_data = {
        'labels': [],
        'data': [],
        'dates': []
    }
    
    current_date = seven_days_ago
    for i in range(7):
        date_str = current_date.strftime('%Y-%m-%d')
        day_name = days[current_date.weekday()]
        response_data['labels'].append(day_name)
        response_data['data'].append(study_data[date_str])
        response_data['dates'].append(date_str)
        current_date += timedelta(days=1)
    
    return jsonify(response_data)
