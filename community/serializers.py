
from .models import Group,  GroupMember
from rest_framework import serializers

class GroupSerializer(serializers.ModelSerializer):

    member_count = serializers.IntegerField(read_only=True)

    class Meta:
        model=Group
        fields=['id', 'owner' , 'icon' , 'name' , 'description' , 'slug' , 'created_at' , 'member_count']
        read_only_fields=['owner' , 'slug' , 'created_at' , 'member_count']

class GroupMemberSerializer(serializers.ModelSerializer):

    class Meta:
        model = GroupMember
        fields = ['id', 'user', 'group', 'joined_at', 'is_admin']
        read_only_fields = ['user', 'joined_at', 'is_admin']