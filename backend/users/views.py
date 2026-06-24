# users/views.py
from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import PasswordResetOTP
from .serializers import UserDetailSerializer, UserRegisterSerializer
from .utils import is_valid_email, send_otp_email, send_otp_sms

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    """
    Handles user creation and returns immediate JWT tokens upon a successful save.
    """
    queryset = User.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = UserRegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Immediate automatic login tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "user": UserDetailSerializer(user, context=self.get_serializer_context()).data,
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Allows authenticated users to fetch or update their profile attributes.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserDetailSerializer

    def get_object(self):
        return self.request.user


class RequestPasswordResetView(generics.GenericAPIView):
    """
    Step 1: Looks up user via matching identifiers and generates an verification OTP token.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        identity = request.data.get('identity', '').strip()
        if not identity:
            return Response({"error": "Username, email, or phone number is required."}, status=status.HTTP_400_BAD_REQUEST)

        # Single optimized lookup matching your user custom fields
        user = User.objects.filter(
            Q(username__iexact=identity) | 
            Q(email__iexact=identity) | 
            Q(phone_number__iexact=identity)
        ).first()
        
        if not user:
            return Response({"error": "No user account linked to that identifier found."}, status=status.HTTP_404_NOT_FOUND)

        # Drop old unused instances to clear replay contexts
        PasswordResetOTP.objects.filter(user=user, is_verified=False).delete()

        # Build fresh active entry
        otp_obj = PasswordResetOTP.generate_otp(user)
        
        print(f"\n[ECHO-READS OTP DISPATCH] Reset key for {user.username}: {otp_obj.otp}\n")
        
        # Determine the delivery channel and target
        success = False
        channel = "unknown"
        target = ""

        if is_valid_email(identity) or (user.email and identity.lower() == user.email.lower()):
            target = user.email
            channel = "email"
            success = send_otp_email(target, otp_obj.otp)
        elif identity == user.phone_number or (user.phone_number and not user.email):
            target = user.phone_number
            channel = "SMS"
            success = send_otp_sms(target, otp_obj.otp)
        else:
            # Fallback based on available fields
            if user.email:
                target = user.email
                channel = "email"
                success = send_otp_email(target, otp_obj.otp)
            elif user.phone_number:
                target = user.phone_number
                channel = "SMS"
                success = send_otp_sms(target, otp_obj.otp)

        if success:
            if channel == "email":
                msg = f"A 6-character confirmation OTP code has been sent to your email address ({target})."
            else:
                msg = f"A 6-character confirmation OTP code has been sent to your mobile number ({target})."
            return Response({"message": msg}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Failed to dispatch confirmation OTP code. Please configure communication settings or verify contact info."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ConfirmPasswordResetView(generics.GenericAPIView):
    """
    Step 2: Authenticates the confirmation OTP code and saves the user's new hashed password.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        identity = request.data.get('identity', '').strip()
        otp_code = request.data.get('otp', '').strip().upper()
        new_password = request.data.get('new_password')

        if not all([identity, otp_code, new_password]):
            return Response({"error": "All fields are required."}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.filter(
            Q(username__iexact=identity) | 
            Q(email__iexact=identity) | 
            Q(phone_number__iexact=identity)
        ).first()

        if not user:
            return Response({"error": "Invalid user context."}, status=status.HTTP_404_NOT_FOUND)

        otp_record = PasswordResetOTP.objects.filter(user=user, otp=otp_code).order_by('-created_at').first()

        if not otp_record or otp_record.is_expired():
            return Response({"error": "Invalid or expired reset OTP code."}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()
        otp_record.delete()

        return Response({"message": "Your password has been securely reset successfully!"}, status=status.HTTP_200_OK)