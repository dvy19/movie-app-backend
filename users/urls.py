from django.urls import path

from .views import  LoginView, RegisterView , UserDetailsView, health_check, getMyProfileDetails, SurveyCreateAPIView, SubmitSurveyResponsesView , delete_account, test_email, forgot_password, verify_reset_otp, reset_password, UserAttendedSurveysView, SurveyAnswerStatsView, UserFollowView,  get_self_follow_record

urlpatterns = [

    path("register/", RegisterView.as_view()),
    path('login/', LoginView.as_view()),

    path('create-user/' , UserDetailsView.as_view()),

    path('delete-account/' , delete_account),

    path('get-user-details/<int:id>/' , UserDetailsView.as_view()),

    path('get-self-profile/' , getMyProfileDetails),

    path('follow/<int:id>/' , UserFollowView.as_view()),

    path('get-own-followers/' ,get_self_follow_record),

    
    path("health-check/" , health_check),

    path('surveys/create/', SurveyCreateAPIView.as_view(), name='survey-create'),
    path("surveys/<int:pk>/", SurveyCreateAPIView.as_view(), name="survey-detail"),

    path("surveys/submit-survey-response/", SubmitSurveyResponsesView.as_view(), name="survey-response"),

    path('test-mail/'  ,test_email ),

    path("forgot-password/" , forgot_password),

    path('verify-reset-otp/', verify_reset_otp, name='verify_reset_otp'),

    path('reset-password/', reset_password, name='reset_password'),

    path(
        'my-attended-surveys/',
        UserAttendedSurveysView.as_view(),
        name='my-attended-surveys'
    ),


    path(
        'survey/<int:survey_id>/answer-stats/',
        SurveyAnswerStatsView.as_view(),
        name='survey-answer-stats'
    ),
    




]