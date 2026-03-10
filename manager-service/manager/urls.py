from django.urls import path
from . import views

urlpatterns = [
    path('manager/register/', views.ManagerRegisterView.as_view()),
    path('manager/login/', views.ManagerLoginView.as_view()),
    path('manager/dashboard/', views.DashboardView.as_view()),
    path('manager/orders/', views.ManagerOrderListView.as_view()),
    path('manager/customers/', views.ManagerCustomerListView.as_view()),
    path('manager/staff/', views.ManagerStaffListView.as_view()),
]
