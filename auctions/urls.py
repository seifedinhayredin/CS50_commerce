from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("createList", views.create_list,name="createList"),
    path("showLists",views.show_List,name="showList"),
    path('displayDetail/<int:id>/', views.display_detail, name="displayDetail"),
    path('watchlist', views.watchlist, name="watchlist"),
    path('add_watchlist/<int:id>/', views.add_watchlist, name='add_watchlist'),
    path('remove_watchlist/<int:id>/', views.remove_watchlist, name='remove_watchlist'),
    path('place_bid/<int:id>/', views.place_bid, name='place_bid'),
    path('close_bid/<int:id>/', views.close_bid, name='close_bid'),
    path('catagories',views.display_catagory,name="catagories"),
    path('catagory/<str:catagory_name>/',views.display_by_catagory,name="catagory_listings"),
    path('remove/<int:id>/',views.delete_Items,name="remove_lists"),
    path('add_comment/<int:id>/',views.add_comment,name="add_comment"),

]
