from django.urls import path
from .internal_views import create_learning_path, get_learning_path_progress, update_item_status, get_pretest_results

urlpatterns = [
    path('create-learning-path/', create_learning_path, name='internal-create-learning-path'),
    path('learning-path/progress/', get_learning_path_progress, name='internal-lp-progress'),
    path('learning-path/pre-test-results/', get_pretest_results, name='internal-pretest-results'),
    path('learning-path/item/complete/', update_item_status, name='internal-lp-item-complete'),
]
