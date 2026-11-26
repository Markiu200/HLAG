from pathlib import PurePath
# Own imports
from lib.base_check import BaseCheck


class NavigationMetaCheck(BaseCheck):
    def check(self, document_node):
        result = dict()
        root_node = self.module_manager.toolbox.root_node
        root_directory = PurePath(self.module_manager.config.get_base_config().get("target_path"))
        if document_node.path == root_directory:
            if document_node.metadata.get("navigation") == "pydocnavigation":
                self.module_manager.toolbox.content_manager.nest_ref(
                    module_="py_doc_navigation",
                    content=None,
                    metadata=dict()
                )
                # ModuleFacade.get_content_manager().get_ref(Card(
                #     node=document_node,
                #     file=False,
                #     meta={"module": "py_doc_navigation"},
                #     content=None
                # ))
        return result
