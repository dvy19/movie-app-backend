from django.urls import path
from .views import GroupView, JoinGroupView, MyGroupsView
from . import views

urlpatterns = [

    path('create-group/', GroupView.as_view()),

    path('get-group/<int:id>/', GroupView.as_view()),

    path('join-group/', GroupView.as_view()),
    path('my-groups/', MyGroupsView.as_view()),


]