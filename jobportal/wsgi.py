import os
import sys

path = '/home/kiran321/online-job-portal'

if path not in sys.path:
    sys.path.append(0,path)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobportal.settings')

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()