from django.urls import path
from .views import GroupView
from . import views

urlpatterns = [

    path('create-group/', GroupView.as_view()),

]