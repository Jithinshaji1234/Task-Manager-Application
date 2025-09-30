from django.shortcuts import render
from rest_framework import generics
from rest_framework.response import Response
from .models import *
from rest_framework import status
from .serializers import *
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
# Create your views here.
class Tasklist(generics.GenericAPIView):
    
    serializer_class=TaskSerializer
    permission_classes=[IsAuthenticated]

    def get(self,request):
        if request.user.role != User.ROLE_USER:
            return Response({"status": "failed","message": "permisson denied","status_code":status.HTTP_403_FORBIDDEN },status.HTTP_403_FORBIDDEN)
        tasks=Task.objects.filter(assigned_to=request.user)
        serializer=self.get_serializer(tasks,many=True)
        return Response({"status":"success","data":serializer.data,"status_code": status.HTTP_200_OK})

class TaskUpdate(generics.GenericAPIView):
    
    serializer_class=TaskSerializer
    permission_classes=[IsAuthenticated]

    def put(self,request,id):
    
        if request.user.role != User.ROLE_USER:
            return Response({"status": "failed","message": "permisson denied","status_code":status.HTTP_403_FORBIDDEN },status.HTTP_403_FORBIDDEN)
    
        task=get_object_or_404(Task,pk=id,assigned_to=request.user)
    
        if 'status' in request.data and request.data['status'] == Task.STATUS_COMPLETED:
            if not request.data.get('completion_report') or not request.data.get('worked_hours'):
                return Response({"status": "failed","message": "Completion report and worked hours are required when marking as completed","status_code":status.HTTP_403_FORBIDDEN },status.HTTP_403_FORBIDDEN)
        serializer=self.get_serializer(task,partial=True,data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"status":"success","data":serializer.data,"status_code": status.HTTP_200_OK})
        return Response({"status": "failed", "message":serializer.errors,"status_code":status.HTTP_400_BAD_REQUEST},status.HTTP_400_BAD_REQUEST)
        
class TaskReport(APIView):
    def get(self,request,id):
        if request.user.role not in [User.ROLE_ADMIN, User.ROLE_SUPERADMIN]:
            return Response({"status": "failed","message": "permisson denied","status_code":status.HTTP_403_FORBIDDEN },status.HTTP_403_FORBIDDEN)
        task = get_object_or_404(Task, pk=id)
        if task.status != Task.STATUS_COMPLETED:
            return Response({"status":"failed",'message': 'Task not completed',"status_code":status.HTTP_403_FORBIDDEN }, status=status.HTTP_400_BAD_REQUEST)
        if request.user.role == User.ROLE_ADMIN:
            if task.assigned_to.manager != request.user:
                return Response({"status":"failed","message": 'Permission denied',"status_code":status.HTTP_400_BAD_REQUEST }, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            "status": "successfull",
            'completion_report': task.completion_report,
            'worked_hours': task.worked_hours,
        })

 