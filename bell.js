// This file contains base64-encoded audio data for the bell sound
const bellSoundBase64 = "data:audio/mp3;base64,SUQzBAAAAAABEVRYWFgAAAAtAAADY29tbWVudABCaWdTb3VuZEJhbmsuY29tIC8gTGFTbXVvKFIpMjAwNN+ZmZmZmZma//sW5ABk//sW5P/7FuQAAP/7FmQAAAD//sW5BAEAAAD//sW5AwEAAAD//sW5BQAAAP/+xbkCAQAAAP/+xbkDAQAAAP/+xbkEAQAAAP/+xbkFAQAAAP/+xbkGAgAAAP/+xbkHAQAAAP/+xbkIAQAAAP/+xbkJAQAAAP/+xbkKAQAAAP/+xbkLAQAAAP/+xbkMAQAAAP/+xbkNAQAAAP/+xbkOAQAAAP/+xbkPAQAAAP/+xbkQAQAAAP/+xbkRAQAAAP/+xbkSAQAAAP/+xbkTAQAAAP/+xbkUAQAAAP/+xbkVAQAAAP/+xbkWAQAAAP/+xbkXAQAAAP/+xbkYAQAAAP/+xbkZAQAAAP/+xbkaAQAAAP/+xbkbAQAAAP/+xbkcAQAAAP/+xbkdAQAAAP/+xbkeAQAAAP/+xbkfAQAAAP/+xbkgAQAAAP/+xbkhAQAAAP/+xbkiAQAAAP/+xbkjAQAAAP/+xbkkAQAAAP/+xbklAQAAAP/+xbkmAQAAAP/+xbknAQAAAP/+xbkoAQAAAP/+xbkpAQAAAP/+xbkqAQAAAP/+xbkrAQAAAP/+xbksAQAAAP/+xbktAQAAAP/+xbkuAQAAAP/+xbkvAQAAAP/+xbkwAQAAAP/+xbkxAQAAAP/+xbkyAQAAAP/+xbkzAQAAAP/+xbk0AQAAAP/+xbk1AQAAAP/+xbk2AQAAAP/+xbk3AQAAAP/+xbk4AQAAAP/+xbk5AQAAAP/+xbk6AQAAAP/+xbk7AQAAAP/+xbk8AQAAAP/+xbk9AQAAAP/+xbk+AQAAAP/+xbk/AQAAAP/+xblAAQAAAP/+xblBAQAAAP/+xblCAQAAAP/+xblDAQAAAP/+xblEAQAAAP/+xblFAQAAAP/+xblGAQAAAP/+xblHAQAAAP/+xblIAQAAAP/+xblJAQAAAP/+xblKAQAAAP/+xblLAQAAAP/+xblMAQAAAP/+xblNAQAAAP/+xblOAQAAAP/+xblPAQAAAP/+xblQAQAAAP/+xblRAQAAAP/+xblSAQAAAP/+xblTAQAAAP/+xblUAQAAAP/+xblVAQAAAP/+xblWAQAAAP/+xblXAQAAAP/+xblYAQAAAP/+xblZAQAAAP/+xblaAQAAAP/+xblbAQAAAP/+xblcAQAAAP/+xbldAQAAAP/+xbleAQAAAP/+xblfAQAAAP/+xblgAQAAAP/+xblhAQAAAP/+xbliAQAAAP/+xbljAQAAAP/+xblkAQAAAP/+xbllAQAAAP/+xblmAQAAAP/+xblnAQAAAP/+xbloAQAAAP/+xblpAQAAAP/+xblqAQAAAP/+xblrAQAAAP/+xblsAQAAAP/+xbltAQAAAP/+xbluAQAAAP/+xblvAQAAAP/+xblwAQAAAP/+xblxAQAAAP/+xblyAQAAAP/+xblzAQAAAP/+xbl0AQAAAP/+xbl1AQAAAP/+xbl2AQAAAP/+xbl3AQAAAP/+xbl4AQAAAP/+xbl5AQAAAP/+xbl6AQAAAP/+xbl7AQAAAP/+xbl8AQAAAP/+xbl9AQAAAP/+xbl+AQAAAP/+xbl/AQAAAP/+xbmAAQAAAP/+xbmBAQAAAP/+xbmCAQAAAP/+xbmDAQAAAP/+xbmEAQAAAP/+xbmFAQAAAP/+xbmGAQAAAP/+xbmHAQAAAP/+xbmIAQAAAP/+xbmJAQAAAP/+xbmKAQAAAP/+xbmLAQAAAP/+xbmMAQAAAP/+xbmNAQAAAP/+xbmOAQAAAP/+xbmPAQAAAP/+xbmQAQAAAP/+xbmRAQAAAP/+xbmSAQAAAP/+xbmTAQAAAP/+xbmUAQAAAP/+xbmVAQAAAP/+xbmWAQAAAP/+xbmXAQAAAP/+xbk=";

// Function to create and return an audio element with the bell sound
function createBellSound() {
    const audio = new Audio(bellSoundBase64);
    audio.volume = 0.5; // Set volume to 50%
    return audio;
}

// Export the function if using modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { createBellSound };
}
