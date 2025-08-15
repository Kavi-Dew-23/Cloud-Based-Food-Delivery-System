from celery import Celery
import os

celery_app = Celery(
    'tasks',
    broker=os.environ.get('REDIS_URL', 'redis://redis:6379/0')
)

@celery_app.task
def create_order_async(order_id):
    print(f"Processing order {order_id} in the background")

