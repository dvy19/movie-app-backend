from django.shortcuts import render

from rest_framework.response import Response
from rest_framework import status

from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from django.db.models import Count
from rest_framework.decorators import api_view, permission_classes


from .serializers import GroupSerializer, GroupMemberSerializer
from .models import Group, GroupMember

# Create your views here.

class GroupView(APIView):

    def post(self,request):

        serializer=GroupSerializer(data=request.data)

        if serializer.is_valid():
            group=serializer.save(owner=request.user)

            GroupMember.objects.get_or_create(
                user=request.user,
                group=group,
                defaults={'is_admin': True}
            )
            return Response(
                {
                    "message": "Group created successfully",  
                    "data": serializer.data
                },
                status=status.HTTP_201_CREATED 
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):

        search_query = request.query_params.get('search', '')

        groups = Group.objects.annotate(
            member_count=Count('memberships')
        ).order_by('-created_at')


        if search_query:
            groups = groups.filter(name__icontains=search_query)

        serializer = GroupSerializer(groups, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_group_by_id(self, request, id):

    try:
        group = Group.objects.annotate(
            member_count=Count('memberships')
        ).get(id=id)

    
    except Exception as e:
            import traceback
            traceback.print_exc()
    
            return Response({
                "error": str(e),
                "type": type(e).__name__
            }, status=500)

    serializer = GroupSerializer(group)

    return Response(serializer.data, status=status.HTTP_200_OK)


class JoinGroupView(APIView):

    #permission_classes = [IsAuthenticated]

    def post(self, request):

        group_id = request.data.get('group_id')

        try:
            group = Group.objects.get(id=group_id)
        except Group.DoesNotExist:
            return Response(
                {"error": "Group not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        membership = GroupMember.objects.filter(
            user=request.user,
            group=group
        ).first()

        # .first() returns the first matching database object 

        if membership:
            created=False
        else:
            membership=GroupMember.objects.create(
                user=request.user,
                grou=group
            )
            created=True

        '''
        membership, created = GroupMember.objects.get_or_create(
            user=request.user,
            group=group
        )
        '''

        if not created:
            return Response(
                {"message": "You are already a member of this group"},
                status=status.HTTP_200_OK
            )

        serializer = GroupMemberSerializer(membership)

        return Response(
            {
                "message": "Successfully joined the group",
                "data": serializer.data
            },
            status=status.HTTP_201_CREATED
        )

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_admin_groups(request):

    groups = Group.objects.filter(owner=request.user)

    serializer = GroupSerializer(groups, many=True)

    return Response(serializer.data, status=200)


class MyGroupsView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        '''
        Remember this syntax
            related_name__field_name
            - memberships → Reverse relationship name.
            - user → Field inside the related model.
            - __ → Django ORM lookup separator.
            This is called a reverse relationship query in Django ORM.
        '''

        groups = Group.objects.filter(
            memberships__user=request.user
        ).order_by('-created_at')

        serializer = GroupSerializer(groups, many=True)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )