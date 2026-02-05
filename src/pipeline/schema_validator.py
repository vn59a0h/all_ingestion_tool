"""Schema validation and mapping module - ensures only predefined schemas are used."""

import json
from pathlib import Path
from typing import Dict, List, Optional


class SchemaValidator:
    """Validates and maps domain/sensitivity to predefined schema names."""
    
    def __init__(self, config_path: str = 'config/schemas.json'):
        """
        Initialize validator with schema configuration.
        
        Args:
            config_path: Path to schemas.json configuration file
        """
        if not Path(config_path).exists():
            raise FileNotFoundError(f"Schema configuration not found: {config_path}")
        
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.fixed_schemas = set(self.config.get('fixed_schemas', []))
        self.domain_mapping = self.config.get('domain_schema_mapping', {})
    
    def get_schema(self, domain_code: str, sensitivity: str) -> str:
        """
        Get the correct schema name for a domain and sensitivity combination.
        
        Args:
            domain_code: Business domain code (e.g., 'mdse', 'mb', 'finance', 'cust', 'supply_chain')
            sensitivity: Data sensitivity level ('hs', 'se', 'ns')
        
        Returns:
            Predefined schema name from config
        
        Raises:
            ValueError: If domain/sensitivity combination is not defined
        """
        sensitivity_lower = str(sensitivity).lower() if sensitivity else 'ns'
        domain_lower = str(domain_code).lower() if domain_code else None
        
        if not domain_lower or domain_lower not in self.domain_mapping:
            raise ValueError(
                f"❌ Invalid domain code: '{domain_code}'. "
                f"Must be one of: {', '.join(self.domain_mapping.keys())}"
            )
        
        if sensitivity_lower not in self.domain_mapping[domain_lower]:
            raise ValueError(
                f"❌ Invalid sensitivity: '{sensitivity}'. "
                f"Must be one of: hs, se, ns"
            )
        
        schema_name = self.domain_mapping[domain_lower][sensitivity_lower]
        return schema_name
    
    def validate_schema(self, schema_name: str) -> bool:
        """
        Validate that a schema name is in the predefined list.
        
        Args:
            schema_name: Schema name to validate
        
        Returns:
            True if schema is valid
        
        Raises:
            ValueError: If schema is not in predefined list
        """
        if schema_name not in self.fixed_schemas:
            raise ValueError(
                f"❌ Schema '{schema_name}' is not in the predefined list. "
                f"Valid schemas: {sorted(self.fixed_schemas)}"
            )
        return True
    
    def list_all_schemas(self) -> List[str]:
        """Return all predefined schema names sorted."""
        return sorted(list(self.fixed_schemas))
    
    def list_domains(self) -> List[str]:
        """Return all supported domain codes."""
        return sorted(list(self.domain_mapping.keys()))
    
    def get_domain_schemas(self, domain_code: str) -> Dict[str, str]:
        """Get all schemas for a specific domain."""
        domain_lower = str(domain_code).lower()
        if domain_lower not in self.domain_mapping:
            raise ValueError(f"Invalid domain: {domain_code}")
        return self.domain_mapping[domain_lower]


# Initialize global validator
def get_validator(config_path: str = 'config/schemas.json') -> SchemaValidator:
    """Get or create global schema validator instance."""
    return SchemaValidator(config_path)
