import os
import sys
import site
print('sys.executable=', sys.executable)
print('sys.prefix=', sys.prefix)
print('sys.base_prefix=', getattr(sys, 'base_prefix', None))
print('sys.base_exec_prefix=', getattr(sys, 'base_exec_prefix', None))
print('site.USER_SITE=', getattr(site, 'USER_SITE', None))
print('site.ENABLE_USER_SITE=', site.ENABLE_USER_SITE)
print('PATH contains Roaming:', any('Roaming' in p for p in sys.path))
print('sys.path sample=', sys.path[:10])
