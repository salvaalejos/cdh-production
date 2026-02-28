import sys
import matplotlib
matplotlib.use('Agg')
sys.path.insert(0, '/var/www/html/cdh')

from src.App import app as application
