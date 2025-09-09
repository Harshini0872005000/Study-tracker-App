from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, TextAreaField, DateField, SubmitField, TimeField, SelectField, IntegerField
from wtforms.validators import DataRequired, NumberRange, Optional, Length
from datetime import date, datetime, time, timedelta

class StudySessionForm(FlaskForm):
    subject = StringField('Subject', validators=[DataRequired()])
    duration = FloatField('Duration (hours)', 
                         validators=[
                             Optional(),
                             NumberRange(min=0.1, message='Duration must be at least 0.1 hours')
                         ],
                         render_kw={"placeholder": "Auto-calculated", "step": "0.1"})
    date = DateField('Date', default=date.today, validators=[DataRequired()])
    start_time = TimeField('Start Time', format='%H:%M', validators=[Optional()])
    end_time = TimeField('End Time', format='%H:%M', validators=[Optional()])
    notes = TextAreaField('Notes')
    
    MOOD_CHOICES = [
        ('', 'Select your mood...'),
        ('happy', '😊 Happy'),
        ('focused', '🎯 Focused'),
        ('tired', '😴 Tired'),
        ('stressed', '😫 Stressed'),
        ('energetic', '⚡ Energetic'),
        ('neutral', '😐 Neutral')
    ]
    
    mood = SelectField('How were you feeling?', 
                      choices=MOOD_CHOICES,
                      validators=[Optional()])
                      
    focus_level = SelectField('Focus Level (1-5)',
                            choices=[
                                ('', 'Rate your focus...'),
                                ('1', '1 - Very Low'),
                                ('2', '2 - Low'),
                                ('3', '3 - Average'),
                                ('4', '4 - High'),
                                ('5', '5 - Very High')
                            ],
                            validators=[Optional()],
                            coerce=lambda x: int(x) if x and x.isdigit() else None)
                            
    distractions = IntegerField('Number of Distractions', 
                              default=0,
                              validators=[Optional(), NumberRange(min=0)],
                              render_kw={"min": "0", "step": "1"})
    
    submit = SubmitField('Save Session')

    def validate(self, **kwargs):
        # Run standard validation first
        if not super().validate():
            return False

        # If either start_time or end_time is provided, both must be provided
        if bool(self.start_time.data) != bool(self.end_time.data):
            self.start_time.errors.append("Both start and end times must be provided together")
            self.end_time.errors.append("Both start and end times must be provided together")
            return False

        # If both times are provided, validate them
        if self.start_time.data and self.end_time.data:
            if self.start_time.data >= self.end_time.data:
                self.start_time.errors.append("Start time must be before end time")
                return False
            
            # Calculate duration in hours
            start_datetime = datetime.combine(self.date.data, self.start_time.data)
            end_datetime = datetime.combine(self.date.data, self.end_time.data)
            
            # If end time is before start time, it means it's the next day
            if end_datetime < start_datetime:
                end_datetime += timedelta(days=1)
                
            time_difference = end_datetime - start_datetime
            self.duration.data = round(time_difference.total_seconds() / 3600, 2)  # Convert to hours
        
        # If no duration is provided and no times are provided, add error
        elif not self.duration.data:
            self.duration.errors.append("Either duration or start/end times must be provided")
            return False
            
        return True


class ScheduledSessionForm(FlaskForm):
    subject = StringField('Subject', validators=[DataRequired(), Length(min=1, max=100)])
    weekday = SelectField('Day of Week', coerce=int, choices=[
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday')
    ], validators=[DataRequired()])
    start_time = TimeField('Start Time', validators=[DataRequired()], format='%H:%M')
    end_time = TimeField('End Time', validators=[DataRequired()], format='%H:%M')
    notes = TextAreaField('Notes', validators=[Optional(), Length(max=500)])
    submit = SubmitField('Save Session')


class ScheduledSessionForm2(FlaskForm):
    subject = StringField('Subject', validators=[DataRequired()])
    start_date = DateField('Start Date', default=date.today, validators=[DataRequired()])
    start_time = TimeField('Start Time', default=lambda: time(9, 0),  # Default to 9:00 AM
                         validators=[DataRequired()])
    end_date = DateField('End Date', default=date.today, validators=[DataRequired()])
    end_time = TimeField('End Time', default=lambda: time(10, 0),  # Default to 10:00 AM
                       validators=[DataRequired()])
    notes = TextAreaField('Notes')
    color = StringField('Color', default='#3b82f6')
    submit = SubmitField('Schedule Session')
    
    def validate(self, **kwargs):
        # First call the parent's validate() method
        if not super().validate():
            return False
            
        # Create datetime objects for time comparison
        start_datetime = datetime.combine(self.start_date.data, self.start_time.data)
        end_datetime = datetime.combine(self.end_date.data, self.end_time.data)
        
        # Check if start date is in the past
        if self.start_date.data < date.today():
            self.start_date.errors.append('Start date cannot be in the past')
            return False
            
        # Check if end date is before start date
        if self.end_date.data < self.start_date.data:
            self.end_date.errors.append('End date cannot be before start date')
            return False
            
        # Check if end time is after start time when on the same day
        if self.start_date.data == self.end_date.data and self.start_time.data >= self.end_time.data:
            self.end_time.errors.append('End time must be after start time')
            return False
            
        # Check if session is too long (more than 8 hours)
        if (end_datetime - start_datetime) > timedelta(hours=8):
            self.end_time.errors.append('Session cannot be longer than 8 hours')
            return False
            
        # Check if session is in the future (with 15-minute buffer)
        if start_datetime < datetime.now() - timedelta(minutes=15):
            self.start_date.errors.append('Cannot schedule sessions in the past')
            return False
            
        return True
