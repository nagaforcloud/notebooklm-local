import os
import sys
import importlib.util
import traceback
from typing import List, Dict, Any, Callable
from config import ROOT_DIR, ENABLE_PLUGINS

# Plugin directory
PLUGINS_DIR = os.path.join(ROOT_DIR, "plugins")

class PluginManager:
    def __init__(self):
        """Initialize plugin manager."""
        self.plugins = {}
        self.plugin_modules = {}
        self._ensure_plugin_directory()
        if ENABLE_PLUGINS:
            self._load_plugins()
    
    def _ensure_plugin_directory(self):
        """Ensure plugins directory exists."""
        os.makedirs(PLUGINS_DIR, exist_ok=True)
    
    def _load_plugins(self):
        """Scan and load all valid plugin modules."""
        if not os.path.exists(PLUGINS_DIR):
            return
        
        # Add plugins directory to Python path
        if PLUGINS_DIR not in sys.path:
            sys.path.insert(0, PLUGINS_DIR)
        
        # Scan for Python files in plugins directory
        for filename in os.listdir(PLUGINS_DIR):
            if filename.endswith('.py') and filename != '__init__.py':
                plugin_name = os.path.splitext(filename)[0]
                plugin_path = os.path.join(PLUGINS_DIR, filename)
                
                try:
                    # Load plugin module
                    spec = importlib.util.spec_from_file_location(plugin_name, plugin_path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    # Validate plugin interface
                    if self._validate_plugin_interface(module):
                        self.plugins[plugin_name] = module
                        self.plugin_modules[plugin_name] = module
                        print(f"Plugin loaded: {plugin_name}")
                    else:
                        print(f"Invalid plugin interface: {plugin_name}")
                        
                except Exception as e:
                    print(f"Error loading plugin {filename}: {e}")
                    traceback.print_exc()
    
    def _validate_plugin_interface(self, module) -> bool:
        """
        Validate that a module implements the required plugin interface.
        Returns True if valid, False otherwise.
        """
        required_functions = ['on_ingest', 'on_question', 'get_ui_elements']
        
        for func_name in required_functions:
            if not hasattr(module, func_name):
                return False
            
            # Check if it's callable
            if not callable(getattr(module, func_name)):
                return False
        
        return True
    
    def call_hook(self, hook_name: str, *args, **kwargs) -> List[Any]:
        """
        Call a specific hook on all plugins.
        Returns list of results from all plugins.
        """
        if not ENABLE_PLUGINS:
            return []
        
        results = []
        
        for plugin_name, module in self.plugins.items():
            try:
                if hasattr(module, hook_name):
                    hook_func = getattr(module, hook_name)
                    result = hook_func(*args, **kwargs)
                    results.append(result)
            except Exception as e:
                print(f"Error calling hook {hook_name} on plugin {plugin_name}: {e}")
                traceback.print_exc()
        
        return results
    
    def get_all_ui_elements(self) -> List[Dict[str, Any]]:
        """
        Get UI elements from all plugins.
        Returns list of UI element dictionaries.
        """
        if not ENABLE_PLUGINS:
            return []
        
        ui_elements = []
        
        for plugin_name, module in self.plugins.items():
            try:
                if hasattr(module, 'get_ui_elements'):
                    elements = module.get_ui_elements()
                    if isinstance(elements, list):
                        # Add plugin identifier to each element
                        for element in elements:
                            element['plugin'] = plugin_name
                        ui_elements.extend(elements)
            except Exception as e:
                print(f"Error getting UI elements from plugin {plugin_name}: {e}")
                traceback.print_exc()
        
        return ui_elements
    
    def execute_plugin_action(self, plugin_name: str, action: str, *args, **kwargs) -> Any:
        """
        Execute a specific action on a plugin.
        Returns the result of the action.
        """
        if not ENABLE_PLUGINS:
            return None
            
        if plugin_name not in self.plugins:
            raise ValueError(f"Plugin {plugin_name} not found")
        
        module = self.plugins[plugin_name]
        
        if hasattr(module, action) and callable(getattr(module, action)):
            try:
                action_func = getattr(module, action)
                return action_func(*args, **kwargs)
            except Exception as e:
                print(f"Error executing action {action} on plugin {plugin_name}: {e}")
                traceback.print_exc()
                return None
        else:
            raise ValueError(f"Action {action} not found in plugin {plugin_name}")
    
    def get_loaded_plugins(self) -> List[str]:
        """Get list of loaded plugin names."""
        return list(self.plugins.keys())
    
    def is_plugin_enabled(self) -> bool:
        """Check if plugins are enabled."""
        return ENABLE_PLUGINS

# Global plugin manager instance
plugin_manager = PluginManager()