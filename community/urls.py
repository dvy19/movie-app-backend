from django.urls import path
from .views import GroupView, JoinGroupView, MyGroupsView, get_group_by_id
from . import views

urlpatterns = [

    path('create-group/', GroupView.as_view()),

    path('get-group/<int:id>/', get_group_by_id),

    path('join-group/', GroupView.as_view()),
    path('my-groups/', MyGroupsView.as_view()),


]