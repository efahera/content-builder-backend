# from django.shortcuts import render

# from rest_framework import viewsets, status
# from rest_framework import generics
# from .models import Page
# from .serializers import PageSerializer

# class PageViewSet(viewsets.ModelViewSet):
#     queryset = Page.objects.all()
#     serializer_class = PageSerializer

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Page
from .serializers import PageSerializer

# added
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


@api_view(['GET', 'PUT', 'DELETE'])
def PageView(request):
    try:
        page = Page.objects.first()
    except Page.DoesNotExist:
        page = None

    if request.method == 'GET':
        if page:
            serializer = PageSerializer(page)
            return Response(serializer.data)
        else:
            # Return default if empty
            return Response({'title': 'Landing Page', 'content': []})

    elif request.method == 'PUT':
        if not page:
            page = Page()

        serializer = PageSerializer(page, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    elif request.method == 'DELETE':
        if page:
            page.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@csrf_exempt
def uploadImage(request):
    if request.method == "POST":
        image = request.FILES.get("image")
        block_id = request.POST.get("id")
        width = request.POST.get("width")
        height = request.POST.get("height")

        if not image:
            return JsonResponse({"error": "No file uploaded"}, status=400)

        from django.core.files.storage import default_storage
        file_name = default_storage.save(f"images/{image.name}", image)
        file_url = f"{request.build_absolute_uri('/media/' + file_name)}"

        if not width or not height:
            width = "100%"
            height = "auto"

        return JsonResponse({
            "id": block_id,
            "type": "image",
            "content": {
                "src": file_url,
                "width": width,
                "height": height
            }
        })

    return JsonResponse({"error": "Invalid request"}, status=405)
