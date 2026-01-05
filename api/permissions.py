from rest_framework import permissions

class IsOwner(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """

    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS REQUESTS.
        # WAIT, this is private data. No read access for others!
        
        # Check if the object has a 'user' attribute (like Baby)
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        # Check if the object has a 'baby' attribute (like Measurement)
        if hasattr(obj, 'baby'):
            return obj.baby.user == request.user
            
        return False
