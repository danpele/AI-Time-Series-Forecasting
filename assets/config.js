// ============================================================
// AITS site configuration (index.html)
// GOOGLE_CLIENT_ID: OAuth client (Web) of the Google Cloud project "MFM Quiz Login",
//   shared with the MFM, SFM, TSA and ATS sites (same origin https://danpele.github.io);
//   the quizzes require "Sign in with Google" with an ASE account (@ase.ro / @stud.ase.ro).
// QUIZ_SCORES_URL: Google Apps Script web app that verifies the Google token and stores the score
//   (to be created: a Google Sheet and an Apps Script project for AITS quiz scores).
//   The AITS quizzes are GRADED (20% of the final grade), so this backend must be configured before the semester.
// ATTENDANCE_FORM_URL / ATTENDANCE_QR_URL: the AITS attendance Google Form and the QR page of its Apps Script
//   project (to be created; attendance is 10% of the grade).
// Values starting with 'YOUR_' are treated as not configured: the site then hides the attendance button,
// shows the quizzes without saving scores, and hides the instructor QR access.
// ============================================================
window.AITS_CONFIG = {
    GOOGLE_CLIENT_ID: '1095360272769-rhjjncfor0gumhev6a0l6tnnrnmdrnna.apps.googleusercontent.com',
    ATTENDANCE_FORM_URL: 'YOUR_ATTENDANCE_FORM_URL',
    ATTENDANCE_QR_URL: 'YOUR_ATTENDANCE_QR_URL',
    // The QR links appear on the site only after one of these accounts signs in with Google
    INSTRUCTORS: ['danpele@ase.ro'],
    QUIZ_SCORES_URL: 'YOUR_QUIZ_SCORES_URL'
};
