from django.contrib.auth.models import User
from .models import AuditEvent


class AuditService:
    """Service for logging audit events."""
    
    @staticmethod
    def log_event(
        actor: User,
        action: str,
        entity_type: str,
        entity_id: int = None,
        previous_value = None,
        new_value = None,
        reason: str = None,
        request_id: str = None,
        ip_address: str = None,
        user_agent: str = None
    ) -> AuditEvent:
        """
        Log an audit event.
        
        Args:
            actor: The user who performed the action
            action: The action performed
            entity_type: The type of entity affected
            entity_id: The ID of the entity affected
            previous_value: The previous value (for changes)
            new_value: The new value (for changes)
            reason: The reason for the action (if applicable)
            request_id: The request ID for correlation
            ip_address: The IP address of the actor
            user_agent: The user agent string
            
        Returns:
            The created AuditEvent
        """
        return AuditEvent.objects.create(
            actor=actor,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            previous_value=previous_value,
            new_value=new_value,
            reason=reason,
            request_id=request_id,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    @staticmethod
    def get_audit_trail(entity_type: str, entity_id: int):
        """
        Get the audit trail for a specific entity.
        
        Args:
            entity_type: The type of entity
            entity_id: The ID of the entity
            
        Returns:
            QuerySet of AuditEvents for the entity
        """
        return AuditEvent.objects.filter(
            entity_type=entity_type,
            entity_id=entity_id
        ).order_by('-created_at')
