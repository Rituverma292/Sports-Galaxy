
from django.contrib import admin
from django.urls import path
from sports import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.Homepage,name='home'),
    path('header/',views.header,name='header'),
    path('about/',views.About,name='about'),
    path('cart/',views.Cart,name='cart'),
    path('badminton/',views.Badminton,name='badminton'),
    path('category/',views.Category,name='category'),
    path('contact/',views.Contact,name='contact'),
    path('cricket/',views.Cricket,name='cricket'),
    path('cycling/',views.Cycling,name='cycling'),
    path('FAQ/',views.faq,name='FAQ'),
    path('Fitness/',views.fitness,name='Fitness'),
    path('sports/',views.Sports,name='sports'),
    path('search/', views.search_products, name='search_products'),
   
    path('other/',views.Other,name='other'),
    path('wear/',views.Wear,name='wear_categories'),
    path('pay/',views.pay,name='pay'),
    path('order-tracking/<int:order_id>/', views.order_tracking, name='order_tracking'),
   

 #login page
  path('register/',views.register,name='register'),
  path('login/',views.Login,name='login'),
  path('logout/', views.logout, name='logout'),
  path('dashboard/',views.dashboard,name='dashboard'),
  
  


  # user details 
  path('udashboard/',views.udashboard,name='udashboard'),
  path("profile1/",views.profile1,name="profile1"),
  path('products/', views.products_page, name='products'),
  path('add-products/',views.add_product,name='add-products'),
  path('place-order/', views.place_order, name='place_order'),

  path("orders/",views.orders,name="orders"),
  path("payments/",views.payments,name="payments"),
  path("feedback/",views.feedback,name="feedback"),
  path("ufeedback/",views.ufeedback,name="ufeedback"),


#admin details
path('adashboard/',views.adashboard,name='adashboard'),
path('admin_login/', views.admin_login, name='admin_login'),
path('manage_users/', views.manage_users, name='manage_users'),
path('manage-orders/', views.manage_orders, name='manage_orders'),
path('update-order-status/<int:order_id>/', views.update_order_status, name='update_order_status'),
path('manage_products/', views.manage_products, name='manage_products'),
path('edit-product/<int:id>/', views.edit_product, name='edit-product'),
path('delete-product/<int:id>/', views.delete_product, name='delete-product'),
path('manage_categories/', views.manage_categories, name='manage_categories'),
path('view_feedback/', views.view_feedback, name='view_feedback'),
path('delete-feedback/<int:feedback_id>/', views.delete_feedback, name='delete_feedback'),
path('admin_logout/', views.admin_logout, name='admin_logout'),



]
