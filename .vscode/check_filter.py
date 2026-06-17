from debugpy._vendored.pydevd._pydevd_bundle.pydevd_filtering import FilesFiltering
f = FilesFiltering()
roots = f._get_default_library_roots()
print('collected roots:')
for r in roots:
    print(r)
