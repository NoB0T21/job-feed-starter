from django.shortcuts import render
from django.http import HttpResponse

def health_check(request):
    try:
        return render(
            request,
            'healthCheck.html',
            context={"healthy": True, "status_code": 200},
            status=200,
        )
    except Exception:
        return render(
            request,
            'healthCheck.html',
            context={"healthy": False, "status_code": 500},
            status=500,
        )