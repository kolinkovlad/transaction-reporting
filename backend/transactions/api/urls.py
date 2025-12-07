from django.urls import path

from transactions.api import views

urlpatterns = [
    path("transactions/", views.TransactionListView.as_view(), name="transaction-list"),
    path("transactions/pivot/", views.PivotView.as_view(), name="transaction-pivot"),
]
