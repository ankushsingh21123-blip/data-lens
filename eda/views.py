import csv
import io
import json
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from .models import Dataset
from . import stats

SAMPLE_CSV = """hours_studied,attendance_pct,score
2,55,41
4,60,52
5,68,57
6,72,63
7,75,66
8,80,71
9,84,74
10,88,79
11,90,82
12,93,86
13,95,88
14,97,91
"""

def health(request):
    return JsonResponse({"status": "ok", "service": "data-lens"})

def _parse_csv(text):
    reader = csv.reader(io.StringIO(text))
    rows = [r for r in reader if any(cell.strip() for cell in r)]
    if len(rows) < 2:
        return None, None
    return rows[0], rows[1:]

@csrf_exempt
def datasets(request):
    if request.method == "GET":
        data = [{"id": d.id, "name": d.name, "columns": d.col_names(), "n_rows": len(d.row_lists())}
                for d in Dataset.objects.order_by("-id")]
        return JsonResponse({"datasets": data})
    if request.method == "POST":
        try:
            body = json.loads(request.body or "{}")
        except json.JSONDecodeError:
            return HttpResponseBadRequest("invalid JSON")
        name = (body.get("name") or "").strip() or "Untitled dataset"
        if body.get("sample"):
            text = SAMPLE_CSV
        else:
            text = body.get("csv") or ""
        cols, rows = _parse_csv(text)
        if not cols:
            return HttpResponseBadRequest("CSV needs a header row and at least one data row")
        d = Dataset.objects.create(name=name, columns=json.dumps(cols), rows=json.dumps(rows))
        return JsonResponse({"id": d.id, "name": d.name, "columns": cols, "n_rows": len(rows)}, status=201)
    return HttpResponseBadRequest("method not allowed")

def dataset_detail(request, pk):
    d = get_object_or_404(Dataset, pk=pk)
    return JsonResponse({"id": d.id, "name": d.name, "columns": d.col_names(),
                         "n_rows": len(d.row_lists()), "preview": d.row_lists()[:5]})

def describe_view(request, pk):
    d = get_object_or_404(Dataset, pk=pk)
    col = request.GET.get("column")
    if col:
        values = d.column_values(col)
        if values is None:
            return HttpResponseBadRequest("unknown column")
        return JsonResponse({"column": col, "stats": stats.describe(values)})
    out = {c: stats.describe(d.column_values(c)) for c in d.col_names()}
    return JsonResponse({"dataset": d.name, "columns": out})

def correlation_view(request, pk):
    d = get_object_or_404(Dataset, pk=pk)
    x, y = request.GET.get("x"), request.GET.get("y")
    if not x or not y:
        return HttpResponseBadRequest("x and y query params required")
    xv, yv = d.column_values(x), d.column_values(y)
    if xv is None or yv is None:
        return HttpResponseBadRequest("unknown column")
    r = stats.pearson(xv, yv)
    if r is None:
        return HttpResponseBadRequest("not enough numeric pairs")
    return JsonResponse({"x": x, "y": y, "pearson_r": r})

def regression_view(request, pk):
    d = get_object_or_404(Dataset, pk=pk)
    x, y = request.GET.get("x"), request.GET.get("y")
    if not x or not y:
        return HttpResponseBadRequest("x and y query params required")
    xv, yv = d.column_values(x), d.column_values(y)
    if xv is None or yv is None:
        return HttpResponseBadRequest("unknown column")
    res = stats.linear_regression(xv, yv)
    if res is None:
        return HttpResponseBadRequest("not enough numeric pairs")
    return JsonResponse({"x": x, "y": y, **res})

def histogram_view(request, pk):
    d = get_object_or_404(Dataset, pk=pk)
    col = request.GET.get("column")
    if not col:
        return HttpResponseBadRequest("column query param required")
    values = d.column_values(col)
    if values is None:
        return HttpResponseBadRequest("unknown column")
    try:
        bins = int(request.GET.get("bins", 10))
    except ValueError:
        return HttpResponseBadRequest("bins must be an integer")
    hist = stats.histogram(values, bins)
    if hist is None:
        return HttpResponseBadRequest("no numeric data")
    return JsonResponse({"column": col, "bins": hist})

def dashboard(request):
    return render(request, "dashboard.html")
