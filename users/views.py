from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404, render
from httpcore import request
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
import traceback
from .models  import Survey, PasswordResetOTP, UserSurveyResponse, Follow
from .serializers import LoginSerializer, RegisterSerializer , UserDetailsSerializer, SurveySerializer , UserSurveyResponseSerializer, VerifyOTPSerializer, UserFollowSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from django.shortcuts import get_object_or_404
from django.db.models import Count

from django.contrib.auth.hashers import check_password
from django.utils import timezone
from datetime import timedelta

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

import random

from django.contrib.auth.hashers import make_password

from django.core.mail import send_mail

from django.contrib.auth import get_user_model

User = get_user_model()

from django.conf import settings

import traceback


from .models import UserDetails

from django.http import JsonResponse

def health_check(request):
    return JsonResponse({
        "status": "ok"
    })



# Create your views here.

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access":  str(refresh.access_token),
    }




class LoginView(APIView):
    permission_classes = [AllowAny]  # no auth needed to login

    def post(self, request):
        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():
            data = serializer.validated_data
            return Response(
                {
                    "message": "Login successful",
                    "role":    data["role"],
                    "tokens":  {
                        "access": data["access"],
                        "refresh": data["refresh"],
                    },
                },
                status=status.HTTP_200_OK,
            )

        # If validation fails, return the errors
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class RegisterView(APIView):
    permission_classes = [AllowAny]  # no auth needed to register

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user   = serializer.save()
            tokens = get_tokens_for_user(user)

            return Response(
                {
                    "message": "Registration successful",
                    "role":    user.role,
                    "tokens":  tokens,
                },
                status=status.HTTP_201_CREATED,
            )

        else:
            # This will show you exactly what failed
            print(serializer.errors)  # Check your terminal/console
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserDetailsView(APIView):


    def get(self, request, id=None):
        
        if id is not None:
            try:
                user_details = UserDetails.objects.select_related("user").get(user_id=id)
                serializer = UserDetailsSerializer(user_details)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except UserDetails.DoesNotExist:
                return Response(
                    {"message": "no user found"},
                    status=status.HTTP_404_NOT_FOUND,
                )

        # List all user details
        queryset = UserDetails.objects.all()
        serializer = UserDetailsSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):

        try:

           

            # 3. Initialize serializer
            serializer = UserDetailsSerializer(data=request.data)


            # 4. Validate serializer
            is_valid = serializer.is_valid()

            

            if not is_valid:
                

                return Response(
                    {
                        "message": "Failed to save profile",
                        "errors": serializer.errors
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

           

            instance = serializer.save(user=request.user)

            

            # 7. Check serialized response data
            response_data = serializer.data

           

            return Response(
                {
                    "message": "Profile saved successfully",
                    "data": response_data
                },
                status=status.HTTP_201_CREATED
            )

        except Exception as e:
            print("\n========== PROFILE POST EXCEPTION ==========")
            print("[ERROR] Exception Type:", type(e).__name__)
            print("[ERROR] Exception Message:", str(e))
            traceback.print_exc()
            print("========== END EXCEPTION ==========\n")

            return Response(
                {
                    "message": "Internal Server Error",
                    "error": str(e),
                    "type": type(e).__name__
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getMyProfileDetails(request):

    try:
        user_details = UserDetails.objects.get(user=request.user)

        serializer = UserDetailsSerializer(user_details)

        return Response(serializer.data, status=status.HTTP_200_OK)

    except UserDetails.DoesNotExist:
        return Response(
            {"message": "Profile not found"},
            status=status.HTTP_404_NOT_FOUND
        )


class SurveyCreateAPIView(APIView):


    def post(self, request):
        

        try:
            serializer = SurveySerializer(data=request.data, context={"request": request})
            is_valid = serializer.is_valid()
           
            if not is_valid:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


            user = request.user if request.user.is_authenticated else None

            survey = serializer.save(created_by=user)

            response_data = {"data": serializer.data}
            return Response(response_data, status=status.HTTP_201_CREATED)

        except Exception as exc:
         
            # Optional: surface the error in dev while debugging (remove in production)
            return Response(
                {
                    "error": type(exc).__name__,
                    "detail": str(exc),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def get(self, request, pk=None):
        queryset = (
            Survey.objects.select_related("created_by")
            .prefetch_related("survey_questions")
        )

        # Single survey by ID: GET /api/surveys/<pk>/
        if pk is not None:
            survey = get_object_or_404(queryset, pk=pk)
            serializer = SurveySerializer(survey, context={"request": request})
            return Response({"data": serializer.data}, status=status.HTTP_200_OK)


        # List surveys: GET /api/surveys/ (optional ?status=published|draft|closed)
        status_param = request.query_params.get("status")
        if status_param:
            queryset = queryset.filter(status=status_param)

        serializer = SurveySerializer(queryset, many=True, context={"request": request})
        return Response({"data": serializer.data}, status=status.HTTP_200_OK)


class UserAttendedSurveysView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        surveys = Survey.objects.filter(
            survey_questions__responses__user=request.user
        ).distinct().prefetch_related(
            'survey_questions__responses'
        )

        data = []

        for survey in surveys:

            questions_data = []

            for question in survey.survey_questions.all():

                # Get this user's response to this question
                response = question.responses.filter(
                    user=request.user
                ).first()

                if response:
                    questions_data.append({
                        "question_id": question.id,
                        "question_text": question.question_text,
                        "selected_choice": response.selected_choice,
                        "has_attended": response.has_attended
                    })

            data.append({
                "survey_id": survey.id,
                "title": survey.title,
                "movie": survey.movie,
                "poster_path": survey.poster_path,
                "questions": questions_data
            })

        return Response(data)

class SubmitSurveyResponsesView(APIView):

    def post(self, request):

        try:
                   
            serializer = UserSurveyResponseSerializer(
                       data=request.data,
                       many=True,
                       context={"request": request},
                   )
           
            # 4. Validate serializer
            # is_valid = serializer.is_valid()
                   
            serializer.is_valid(raise_exception=True)
            serializer.save()  # Calls create() once for each of the 4 items
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
                print("\n========== PROFILE POST EXCEPTION ==========")
                print("[ERROR] Exception Type:", type(e).__name__)
                print("[ERROR] Exception Message:", str(e))
                traceback.print_exc()
                print("========== END EXCEPTION ==========\n")
    
                return Response(
                    {
                        "message": "Internal Server Error",
                        "error": str(e),
                        "type": type(e).__name__
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

''' sample post json

[
  { "question": 1, "selected_choice": "excellent", "has_attended": true },
  { "question": 2, "selected_choice": "10", "has_attended": true },
  { "question": 3, "selected_choice": "mid", "has_attended": true },
  { "question": 4, "selected_choice": worse, "has_attended": false }
]


'''


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_account(request):

    user = request.user
    user.delete()

    return Response(
        {"message": "Account deleted successfully"},
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def test_email(request):
    try:
        result = send_mail(
            subject="Test Email",
            message="Brevo SMTP is working!",
            from_email=None,
            recipient_list=["your_email@gmail.com"],
            fail_silently=False
        )

        return Response({"result": result})

    except Exception as e:
        import traceback
        traceback.print_exc()

        return Response({
            "error": str(e),
            "type": type(e).__name__
        }, status=500)



@api_view(['POST'])
@permission_classes([AllowAny])
def forgot_password(request):

    email = request.data.get('email')

    if not email:
        return Response(
            {"error": "Email is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response(
            {"error": "No account found with this email"},
            status=status.HTTP_404_NOT_FOUND
        )

    # Delete previous OTPs
    PasswordResetOTP.objects.filter(user=user).delete()

    # Generate 6-digit OTP
    otp = str(random.randint(100000, 999999))

    # Save hashed OTP
    PasswordResetOTP.objects.create(
        user=user,
        otp=make_password(otp)
    )

    try:
        print("Starting SMTP email delivery")

        send_mail(
            subject="Password Reset OTP",
            message=f"Your OTP is {otp}. It expires in 5 minutes.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False
        )

       #  print("Email sent in:", time.time() - start, "seconds")

    except Exception as e:
        print("EMAIL ERROR:", repr(e))
       #  print("Time elapsed:", time.time() - start)


    return Response(
        {"message": "OTP sent successfully"},
        status=status.HTTP_200_OK
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_reset_otp(request):

    serializer = VerifyOTPSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    email = serializer.validated_data['email']
    otp = serializer.validated_data['otp']

    try:
        user = User.objects.get(email=email)
        otp_obj = PasswordResetOTP.objects.get(user=user)
    except (User.DoesNotExist, PasswordResetOTP.DoesNotExist):
        return Response(
            {"error": "Invalid OTP request"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Check expiry
    if timezone.now() - otp_obj.created_at > timedelta(minutes=5):
        otp_obj.delete()

        return Response(
            {"error": "OTP expired"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Limit attempts
    if otp_obj.attempts >= 5:
        otp_obj.delete()

        return Response(
            {"error": "Maximum attempts exceeded"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Verify OTP
    if not check_password(otp, otp_obj.otp):
        otp_obj.attempts += 1
        otp_obj.save(update_fields=['attempts'])

        return Response(
            {"error": "Invalid OTP"},
            status=status.HTTP_400_BAD_REQUEST
        )

    otp_obj.is_verified = True
    otp_obj.save(update_fields=['is_verified'])

    return Response(
        {"message": "OTP verified successfully"},
        status=status.HTTP_200_OK
    )



@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):

    email = request.data.get('email')
    new_password = request.data.get('new_password')
    confirm_password = request.data.get('confirm_password')

    if not email or not new_password or not confirm_password:
        return Response(
            {"error": "All fields are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if new_password != confirm_password:
        return Response(
            {"error": "Passwords do not match"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(email=email)
        otp_obj = PasswordResetOTP.objects.get(user=user)

    except (User.DoesNotExist, PasswordResetOTP.DoesNotExist):
        return Response(
            {"error": "Invalid password reset request"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not otp_obj.is_verified:
        return Response(
            {"error": "OTP verification required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Update password
    user.set_password(new_password)
    user.save()

    # Delete OTP after successful reset
    otp_obj.delete()

    return Response(
        {"message": "Password reset successfully"},
        status=status.HTTP_200_OK
    )



class UserFollowView(APIView):

    def post(self,request , id):

        user_details=UserDetails.objects.get(id=id)

        to_follow=user_details.user

        if(to_follow==request.user):
            return Response(
                    {"error": "You cannot follow yourself"},
                    status=400
                )

        follow, create=Follow.object.get_or_create(

            follower=request.user,
            following=to_follow
        )

        if not create:
                return Response(
                    {"message": "Already following this user"},
                    status=400
                )

        return Response(
                {"message": "User followed successfully"},
                status=201
            )

    def get(self, request, id):

        try:
            user_details = UserDetails.objects.get(id=id)

            serializer = UserFollowSerializer(
                user_details,
                context={'request': request}
            )

            return Response(serializer.data, status=200)

        except UserDetails.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=404
            )


@api_view(["GET"])
def get_self_follow_record():

    user_details=UserDetails.objects.get(
        user=request.user
    )

    serializer=UserFollowSerializer(
        user_details,
        context={'request': request}
    )
    return Response(serializer.data, status=200)


class SurveyAnswerStatsView(APIView):

    def get(self, request, survey_id):

        survey = get_object_or_404(Survey, id=survey_id)

        questions = survey.survey_questions.all()

        result = []

        for question in questions:

            responses = UserSurveyResponse.objects.filter(
                question=question
            ).exclude(
                selected_choice__isnull=True
            ).exclude(
                selected_choice=''
            )

            total_responses = responses.count()

            stats = responses.values(
                'selected_choice'
            ).annotate(
                total=Count('id')
            )

            choices = []

            for item in stats:

                count = item['total']

                percentage = (
                    round((count / total_responses) * 100, 2)
                    if total_responses > 0 else 0
                )

                choices.append({
                    "choice": item['selected_choice'],
                    "count": count,
                    "percentage": percentage
                })

            result.append({
                "question_id": question.id,
                "question": question.question_text,
                "total_responses": total_responses,
                "choices": choices
            })

        return Response({
            "survey_id": survey.id,
            "survey": survey.movie,
            "questions": result
        }, status=status.HTTP_200_OK)


 