import os
import sys
import site
print('PYTHONNOUSERSITE=', os.environ.get('PYTHONNOUSERSITE'))
print('ENABLE_USER_SITE=', site.ENABLE_USER_SITE)
print('USER_SITE=', getattr(site, 'USER_SITE', None))
print('getusersitepackages=', site.getusersitepackages() if hasattr(site, 'getusersitepackages') else None)
print('exists(USER_SITE)=', os.path.exists(getattr(site, 'USER_SITE', '')))
try:
    print('realpath(USER_SITE)=', os.path.realpath(getattr(site, 'USER_SITE', '')))
except Exception as e:
    print('realpath(USER_SITE) error:', type(e).__name__, e)
if hasattr(site, 'getusersitepackages'):
    try:
        p = site.getusersitepackages()
        print('exists(getusersitepackages)=', os.path.exists(p))
        print('realpath(getusersitepackages)=', os.path.realpath(p))
    except Exception as e:
        print('realpath(getusersitepackages) error:', type(e).__name__, e)
print('sys.path includes Roaming:', [p for p in sys.path if 'Roaming' in p])
print('sys.path[0:20]=', sys.path[:20])
