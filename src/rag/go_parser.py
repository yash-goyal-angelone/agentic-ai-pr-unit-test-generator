"""
Go code parser for extracting code structure.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class GoFunction:
    """Represents a Go function."""

    name: str
    receiver: Optional[str] = None  # For methods
    signature: str = ""
    body: str = ""
    start_line: int = 0
    end_line: int = 0
    doc_comment: str = ""
    is_exported: bool = False
    is_test: bool = False


@dataclass
class GoStruct:
    """Represents a Go struct."""

    name: str
    fields: list[str] = field(default_factory=list)
    start_line: int = 0
    end_line: int = 0
    doc_comment: str = ""
    is_exported: bool = False


@dataclass
class GoInterface:
    """Represents a Go interface."""

    name: str
    methods: list[str] = field(default_factory=list)
    start_line: int = 0
    end_line: int = 0
    doc_comment: str = ""
    is_exported: bool = False


@dataclass
class GoFile:
    """Represents a parsed Go file."""

    path: str
    package_name: str
    imports: list[str] = field(default_factory=list)
    functions: list[GoFunction] = field(default_factory=list)
    structs: list[GoStruct] = field(default_factory=list)
    interfaces: list[GoInterface] = field(default_factory=list)
    is_test_file: bool = False


class GoParser:
    """
    Simple Go parser for extracting code structure.
    
    This is a regex-based parser for speed. For production use,
    consider using tree-sitter-go for more accurate parsing.
    """

    # Regex patterns
    PACKAGE_PATTERN = re.compile(r"^package\s+(\w+)", re.MULTILINE)
    IMPORT_PATTERN = re.compile(r'import\s+(?:"([^"]+)"|\(\s*((?:[^)]+))\s*\))', re.MULTILINE)
    FUNC_PATTERN = re.compile(
        r"(?P<doc>(?://[^\n]*\n)*)"
        r"func\s+(?:\((?P<receiver>[^)]+)\)\s+)?(?P<name>\w+)\s*\((?P<params>[^)]*)\)\s*"
        r"(?:(?P<returns>[^{]+))?\s*\{",
        re.MULTILINE,
    )
    STRUCT_PATTERN = re.compile(
        r"(?P<doc>(?://[^\n]*\n)*)"
        r"type\s+(?P<name>\w+)\s+struct\s*\{",
        re.MULTILINE,
    )
    INTERFACE_PATTERN = re.compile(
        r"(?P<doc>(?://[^\n]*\n)*)"
        r"type\s+(?P<name>\w+)\s+interface\s*\{",
        re.MULTILINE,
    )

    def parse_file(self, file_path: Path) -> Optional[GoFile]:
        """
        Parse a Go file and extract its structure.
        
        Args:
            file_path: Path to Go file
            
        Returns:
            GoFile with parsed structure, or None on error
        """
        try:
            content = file_path.read_text(encoding="utf-8")
            return self.parse_content(str(file_path), content)
        except Exception:
            return None

    def parse_content(self, path: str, content: str) -> GoFile:
        """
        Parse Go content and extract structure.
        
        Args:
            path: File path for reference
            content: Go source code
            
        Returns:
            GoFile with parsed structure
        """
        # Extract package name
        package_match = self.PACKAGE_PATTERN.search(content)
        package_name = package_match.group(1) if package_match else ""

        # Determine if test file
        is_test = path.endswith("_test.go")

        # Extract imports
        imports = self._extract_imports(content)

        # Extract functions
        functions = self._extract_functions(content)

        # Extract structs
        structs = self._extract_structs(content)

        # Extract interfaces
        interfaces = self._extract_interfaces(content)

        return GoFile(
            path=path,
            package_name=package_name,
            imports=imports,
            functions=functions,
            structs=structs,
            interfaces=interfaces,
            is_test_file=is_test,
        )

    def _extract_imports(self, content: str) -> list[str]:
        """Extract import statements."""
        imports = []
        
        for match in self.IMPORT_PATTERN.finditer(content):
            single = match.group(1)
            multi = match.group(2)
            
            if single:
                imports.append(single)
            elif multi:
                for line in multi.strip().split("\n"):
                    line = line.strip().strip('"')
                    if line:
                        # Handle aliased imports
                        parts = line.split()
                        if len(parts) == 2:
                            imports.append(parts[1].strip('"'))
                        else:
                            imports.append(line.strip('"'))
        
        return imports

    def _extract_functions(self, content: str) -> list[GoFunction]:
        """Extract function definitions."""
        functions = []
        lines = content.split("\n")
        
        for match in self.FUNC_PATTERN.finditer(content):
            name = match.group("name")
            receiver = match.group("receiver")
            params = match.group("params")
            returns = match.group("returns") or ""
            doc = match.group("doc") or ""
            
            # Calculate line numbers
            start_pos = match.start()
            start_line = content[:start_pos].count("\n") + 1
            
            # Find function body end (count braces)
            body_start = match.end()
            body, end_line = self._find_block_end(content, body_start, start_line)
            
            # Build signature
            receiver_str = f"({receiver}) " if receiver else ""
            signature = f"func {receiver_str}{name}({params}){returns}"
            
            func = GoFunction(
                name=name,
                receiver=receiver,
                signature=signature.strip(),
                body=body,
                start_line=start_line,
                end_line=end_line,
                doc_comment=doc.strip(),
                is_exported=name[0].isupper() if name else False,
                is_test=name.startswith("Test"),
            )
            functions.append(func)
        
        return functions

    def _extract_structs(self, content: str) -> list[GoStruct]:
        """Extract struct definitions."""
        structs = []
        
        for match in self.STRUCT_PATTERN.finditer(content):
            name = match.group("name")
            doc = match.group("doc") or ""
            
            start_pos = match.start()
            start_line = content[:start_pos].count("\n") + 1
            
            # Find struct body end
            body_start = match.end()
            body, end_line = self._find_block_end(content, body_start, start_line)
            
            # Extract fields from body
            fields = self._extract_struct_fields(body)
            
            struct = GoStruct(
                name=name,
                fields=fields,
                start_line=start_line,
                end_line=end_line,
                doc_comment=doc.strip(),
                is_exported=name[0].isupper() if name else False,
            )
            structs.append(struct)
        
        return structs

    def _extract_interfaces(self, content: str) -> list[GoInterface]:
        """Extract interface definitions."""
        interfaces = []
        
        for match in self.INTERFACE_PATTERN.finditer(content):
            name = match.group("name")
            doc = match.group("doc") or ""
            
            start_pos = match.start()
            start_line = content[:start_pos].count("\n") + 1
            
            # Find interface body end
            body_start = match.end()
            body, end_line = self._find_block_end(content, body_start, start_line)
            
            # Extract method signatures
            methods = [line.strip() for line in body.split("\n") if line.strip()]
            
            interface = GoInterface(
                name=name,
                methods=methods,
                start_line=start_line,
                end_line=end_line,
                doc_comment=doc.strip(),
                is_exported=name[0].isupper() if name else False,
            )
            interfaces.append(interface)
        
        return interfaces

    def _find_block_end(
        self,
        content: str,
        start: int,
        start_line: int,
    ) -> tuple[str, int]:
        """Find the end of a code block by matching braces."""
        brace_count = 1
        pos = start
        
        while pos < len(content) and brace_count > 0:
            char = content[pos]
            if char == "{":
                brace_count += 1
            elif char == "}":
                brace_count -= 1
            pos += 1
        
        body = content[start:pos - 1]
        end_line = start_line + body.count("\n")
        
        return body, end_line

    def _extract_struct_fields(self, body: str) -> list[str]:
        """Extract field definitions from struct body."""
        fields = []
        for line in body.split("\n"):
            line = line.strip()
            if line and not line.startswith("//"):
                fields.append(line)
        return fields

