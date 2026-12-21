from django.urls import path
from .views import GroupView
from . import views

urlpatterns = [
    
    path('create-view/', GroupView.as_view()),

]