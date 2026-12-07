import json
import logging
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from jobfeed.feed import is_fresher, load, search

logger = logging.getLogger(__name__)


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


def _apply_experience_filter(jobs, city=None, role_contains=None, experience="", fresher_only=True):
    exp = (experience or "").strip()
    exp_lower = exp.lower()

    if exp_lower == "all":
        return search(jobs, city=city, role_contains=role_contains, fresher_only=False)
    if exp_lower == "experienced":
        results = search(jobs, city=city, role_contains=role_contains, fresher_only=False)
        return [j for j in results if not is_fresher(j)]
    if exp_lower in ("", "fresher"):
        return search(jobs, city=city, role_contains=role_contains, fresher_only=fresher_only)

    results = search(jobs, city=city, role_contains=role_contains, fresher_only=False)
    return [j for j in results if j.get("experience", "").strip().lower() == exp_lower]


def job_list(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    try:
        city = request.GET.get("city")
        role_contains = request.GET.get("q")
        experience = request.GET.get("experience", "")
        fresher_param = request.GET.get("fresher_only", "true").strip().lower()
        fresher_only = fresher_param not in {"false", "0", "no"}

        jobs = load(settings.BASE_DIR / "data" / "jobs.json")
        results = _apply_experience_filter(
            jobs,
            city=city,
            role_contains=role_contains,
            experience=experience,
            fresher_only=fresher_only,
        )
        return JsonResponse(results, safe=False, status=200)
    except FileNotFoundError:
        return JsonResponse({"error": "Jobs data file not found"}, status=404)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid jobs data format"}, status=500)
    except Exception:
        logger.exception("Unexpected error in job_list")
        return JsonResponse({"error": "Internal server error"}, status=500)


def job_feed_page(request):
    try:
        city = request.GET.get("city", "").strip()
        q = request.GET.get("q", "").strip()
        experience = request.GET.get("experience", "fresher").strip() or "fresher"

        all_jobs = load(settings.BASE_DIR / "data" / "jobs.json")
        all_cleaned = search(all_jobs, fresher_only=False)
        cities = sorted({job["city"] for job in all_cleaned})
        experiences = sorted({job["experience"] for job in all_cleaned if job.get("experience")})
        filtered = _apply_experience_filter(
            all_jobs,
            city=city or None,
            role_contains=q or None,
            experience=experience,
            fresher_only=True,
        )

        return render(
            request,
            "jobList.html",
            context={
                "jobs": filtered,
                "cities": cities,
                "experiences": experiences,
                "selected_city": city,
                "selected_q": q,
                "selected_experience": experience,
            },
            status=200,
        )
    except Exception:
        logger.exception("Unexpected error in job_feed_page")
        return render(
            request,
            "jobList.html",
            context={
                "jobs": [],
                "cities": [],
                "experiences": [],
                "selected_city": "",
                "selected_q": "",
                "selected_experience": "fresher",
            },
            status=500,
        )