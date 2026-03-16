from functools import wraps

from drf_spectacular.hooks import preprocess_exclude_path_format
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import action
from drf_spectacular.utils import OpenApiParameter, extend_schema, \
    OpenApiExample

class BatchOpsMixins:
    """
    Mixin that adds batch operations capability to ModelViewSet.
    
    Supported operations:
    - batch_create: Create multiple objects in one request
    - batch_update: Update multiple objects in one request
    - batch_partial_update: Partially update multiple objects
    - batch_destroy: Delete multiple objects
    
    Add batch_ops = ['create', 'update', 'partial_update', 'destroy']
    to your ViewSet to enable specific operations.
    """
    
    # Default operations to enable
    batch_ops = ['create']
    
    def __init_subclass__(cls, **kwargs):
        """Apply batch operations when mixin is used"""
        super().__init_subclass__(**kwargs)
        
        # Get operations to enable from child class
        batch_ops = getattr(cls, 'batch_ops', BatchOpsMixins.batch_ops)
        tag = getattr(cls, 'swagger_tag', None)
        if not tag:
            tag = getattr(cls, '_spectacular_tags', None)
        if not tag:
            tag = [cls.__name__.replace('ViewSet', '')]
        # Add batch operations
        if 'create' in batch_ops:
            @wraps(BatchOpsMixins.batch_create)
            def wrapped_batch_create(self, request, *args, **kwargs):
                return BatchOpsMixins.batch_create(self, request, *args, **kwargs)
            cls.batch_create = extend_schema(
                tags=tag,
                request=cls.serializer_class(many=True),
                responses={201: cls.serializer_class(many=True)},
                parameters=[
                    OpenApiParameter(
                        name='ids',
                        type={'type': 'array', 'items': {'type': 'integer'}},
                        description='A list of IDs to destroy.',
                        required=False
                    ),
                ],
                description='Create multiple objects in a single request'
            )(wrapped_batch_create)
        if 'update' in batch_ops:
            @wraps(BatchOpsMixins.batch_update)
            def wrapped_batch_update(self, request, *args, **kwargs):
                return BatchOpsMixins.batch_update(self, request, *args, **kwargs)
            cls.batch_update = extend_schema(
                tags=tag,
                request=cls.serializer_class(many=True),
                responses={200: cls.serializer_class(many=True)},
                examples=[
                    OpenApiExample(
                        'Batch Update',
                        summary='Update multiple objects',
                        description='Submit an array of objects with IDs to update multiple records',
                        value=[BatchOpsMixins._generate_example(cls, include_id=True)],
                        request_only=True
                    )
                ],
                description='Update multiple objects in a single request'
            )(wrapped_batch_update)
        if 'partial_update' in batch_ops:
            @wraps(BatchOpsMixins.batch_partial_update)
            def wrapped_batch_partial_update(self, request, *args, **kwargs):
                return BatchOpsMixins.batch_partial_update(self, request, *args, **kwargs)
            cls.batch_partial_update = extend_schema(
                tags=tag,
                request=cls.serializer_class(many=True),
                responses={200: cls.serializer_class(many=True)},
                description='Partially update multiple objects in a single request'
            )(wrapped_batch_partial_update)
        if 'destroy' in batch_ops:
            @wraps(BatchOpsMixins.batch_destroy)
            def wrapped_batch_destroy(self, request, *args, **kwargs):
                return BatchOpsMixins.batch_destroy(self, request, *args, **kwargs)
            cls.batch_destroy = extend_schema(
                tags=tag,
                parameters=[
                    OpenApiParameter(
                        name='ids',
                        type={'type': 'array', 'items': {'type': 'integer'}},
                        description='A list of IDs to destroy.',
                        required=False
                    ),
                ],
                responses={204: None},
                description='Delete multiple objects in a single request'
            )(wrapped_batch_destroy)

    @classmethod
    def _generate_example(cls, view_cls, include_id=False):
        """Generate example based on model fields"""
        example = {}
        if include_id:
            example['id'] = 1
            
        if hasattr(view_cls, 'serializer_class') and hasattr(view_cls.serializer_class, 'Meta') and hasattr(view_cls.serializer_class.Meta, 'model'):
            model = view_cls.serializer_class.Meta.model
            for field in model._meta.fields:
                if field.primary_key and not include_id:
                    continue
                if field.is_relation:
                    example[field.name] = 1
                elif field.get_internal_type() == 'DateTimeField':
                    example[field.name] = "2023-01-01T00:00:00Z"
                elif field.get_internal_type() == 'DateField':
                    example[field.name] = "2023-01-01"
                elif field.get_internal_type() == 'TimeField':
                    example[field.name] = "12:00:00"
                elif field.get_internal_type() in ('IntegerField', 'PositiveIntegerField'):
                    example[field.name] = 1
                elif field.get_internal_type() == 'BooleanField':
                    example[field.name] = True
                else:
                    example[field.name] = f"Example {field.name}"
        return example
    
    @action(detail=False, methods=['post'])
    def batch_create(self, request):
        """Create multiple objects at once"""
        serializer = self.get_serializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)
        
        # Use bulk_create for better performance
        model = self.get_queryset().model
        instances = model.objects.bulk_create([
            model(**item) for item in serializer.validated_data
        ])
        
        # Serialize the created instances
        response_serializer = self.get_serializer(instances, many=True)
        
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=False, methods=['put'])
    def batch_update(self, request):
        """Update multiple objects at once"""
        serializer = self.get_serializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)
        
        # Extract IDs
        ids = [item.get('id') for item in serializer.validated_data]
        if not all(ids):
            return Response(
                {"error": "All objects must have an ID"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Bulk update
        model = self.get_queryset().model
        instances = []
        for item in serializer.validated_data:
            item_id = item.pop('id')
            instance = model.objects.get(id=item_id)
            for key, value in item.items():
                setattr(instance, key, value)
            instance.save()
            instances.append(instance)
        
        response_serializer = self.get_serializer(instances, many=True)
        return Response(response_serializer.data)

    @action(detail=False, methods=['patch'])
    def batch_partial_update(self, request):
        """Partially update multiple objects at once"""
        # Similar to batch_update but mark serializer as partial
        serializer = self.get_serializer(data=request.data, many=True, partial=True)
        serializer.is_valid(raise_exception=True)
        
        # Extract IDs
        ids = [item.get('id') for item in serializer.validated_data]
        if not all(ids):
            return Response(
                {"error": "All objects must have an ID"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Bulk partial update
        model = self.get_queryset().model
        instances = []
        for item in serializer.validated_data:
            item_id = item.pop('id')
            instance = model.objects.get(id=item_id)
            for key, value in item.items():
                setattr(instance, key, value)
            instance.save()
            instances.append(instance)
        
        response_serializer = self.get_serializer(instances, many=True)
        return Response(response_serializer.data)
    
    @action(detail=False, methods=['delete'])
    def batch_destroy(self, request):
        """Delete multiple objects at once"""
        ids = request.query_params.getlist('ids', [])

        if not ids:
            return Response({"error": "No IDs provided for deletion"},
                status=status.HTTP_400_BAD_REQUEST)
        # Bulk delete
        deleted_count = self.get_queryset().filter(id__in=ids).delete()[0]
        
        return Response(
            {"deleted": deleted_count},
            status=status.HTTP_200_OK
        )