import sys
from functools import lru_cache
from drf_spectacular.utils import OpenApiParameter, extend_schema, \
    extend_schema_view
from rest_framework import serializers
from drf_spectacular.extensions import OpenApiSerializerFieldExtension
from drf_spectacular.plumbing import build_basic_type
from drf_spectacular.types import OpenApiTypes


class LeveledSerializerMixin:
    """
    Mixin that adds support for nested serialization depth through query parameters.
    Add this to any ViewSet that uses LeveledModelSerializers.
    """

    def __init_subclass__(cls, **kwargs):
        """Automatically apply schema extension when mixin is used"""
        super().__init_subclass__(**kwargs)
        return extend_schema_view(
            list=cls.extend_schema_with_level(),
            retrieve=cls.extend_schema_with_level(),
        )(cls)

    @property
    def level_param(self):
        try:
            return max(int(self.request.query_params.get('max-level', 1)), 0)
        except (ValueError, TypeError):
            return 1

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['level'] = self.level_param
        return context

    @classmethod
    def extend_schema_with_level(cls, **kwargs):
        return extend_schema(
            parameters=[
                OpenApiParameter(
                    name='max-level',
                    type=int,
                    location=OpenApiParameter.QUERY,
                    description='Maximum nesting level for serialized objects.'
                                'Use with causion of circular references',
                    default=1,
                    required=False,
                )
            ],
            **kwargs
        )

class LeveledModelSerializer(serializers.ModelSerializer):
    """Base serializer that automatically handles nested serialization with caching"""
    
    # Class-level cache for serializers
    _serializer_cache = {}
    
    @classmethod
    @lru_cache(maxsize=None)
    def _get_serializer_for_model(cls, model):
        """Cached method to find or create serializer for a model"""
        cache_key = f"{model.__module__}.{model.__name__}"
        if cache_key in cls._serializer_cache:
            return cls._serializer_cache[cache_key]
        print(cache_key)
        # Look in the same module
        module = sys.modules[cls.__module__]
        
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (isinstance(attr, type) and 
                issubclass(attr, LeveledModelSerializer) and 
                hasattr(attr, 'Meta') and 
                getattr(attr.Meta, 'model', None) == model):
                cls._serializer_cache[cache_key] = attr
                return attr
        
        # Create dynamic serializer if none found
        dynamic_serializer = type(
            f'Dynamic{model.__name__}Serializer',
            (LeveledModelSerializer,),
            {
                'Meta': type('Meta', (), {
                    'model': model,
                    'fields': '__all__'
                })
            }
        )
        cls._serializer_cache[cache_key] = dynamic_serializer
        return dynamic_serializer

    def get_fields(self):
        """Override get_fields to handle automatic field conversion with caching"""
        fields = super().get_fields()
        
        # Process each field
        for field_name, field in fields.items():
            if isinstance(field, serializers.PrimaryKeyRelatedField):
                model_field = self.Meta.model._meta.get_field(field_name)
                if model_field.is_relation:
                    related_model = model_field.related_model
                    # Keep PrimaryKeyRelatedField for write operations
                    pk_field = field
                    
                    # Add nested serialization for read operations if we have levels
                    if self.level > 0:
                        serializer_class = self._get_serializer_for_model(related_model)
                        fields[field_name] = LeveledNestedField(
                            serializer_class,
                            pk_field=pk_field,
                            level=self.level - 1
                        )
        
        return fields

    def __init__(self, *args, **kwargs):
        """Initialize with level tracking"""
        self.level = kwargs.pop('level', kwargs.get('context', {}).get('level', 1))
        if 'context' not in kwargs:
            kwargs['context'] = {}
        kwargs['context']['level'] = self.level
        super().__init__(*args, **kwargs)


class LeveledNestedField(serializers.Field):
    """Field that adjusts serialization depth based on level"""

    class Meta:
        swagger_schema_fields = {
            'type': 'object',  # or 'integer' for pk-only responses
            'description': 'Nested object or primary key depending on level'
        }

    def __init__(self, serializer_class, pk_field=None, **kwargs):
        self.serializer_class = serializer_class
        self.pk_field = pk_field
        self.level = kwargs.pop('level', None)
        super().__init__(**kwargs)

    def to_representation(self, value):
        if value is None:
            return None

        if self.level > 0:
            serializer = self.serializer_class(
                value,
                context={'level': self.level}
            )
            return serializer.data
        else:
            return value.pk

    def to_internal_value(self, data):
        if self.pk_field is None:
            raise serializers.ValidationError("Write operations not supported")
        return self.pk_field.to_internal_value(data)

class LeveledNestedFieldSchema(OpenApiSerializerFieldExtension):
    target_class = 'elisa.utils.LeveledSerializer.LeveledNestedField'

    def map_serializer_field(self, auto_schema, direction):
        if direction == 'request':
            # For write operations, use integer (PK)
            return build_basic_type(OpenApiTypes.INT)
        else:
            # For read operations, use the nested serializer schema if level > 0
            level = getattr(self.target, 'level', 0)
            if level and level > 0:
                return auto_schema.resolve_serializer(self.target.serializer_class, direction).ref
            else:
                return build_basic_type(OpenApiTypes.INT)
