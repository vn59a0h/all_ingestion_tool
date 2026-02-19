import json
from pathlib import Path


def _read_text_with_fallback(file_path: Path) -> list:
    for encoding in ("utf-8", "cp1252", "latin-1"):
        try:
            with open(file_path, "r", encoding=encoding) as f:
                return [line.rstrip("\r\n") for line in f.readlines()]
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("utf-8", b"", 0, 1, "Unable to decode file with utf-8/cp1252/latin-1")


def parse_sap_table_to_json(file_path, output_file=None):
    try:
        # Convert to Path object for easier manipulation
        file_path = Path(file_path)
        
        # Extract banner name from filename (e.g., "Builders-A071.txt" → "Builders")
        filename = file_path.stem  # Gets filename without extension
        banner_name = filename.split('-')[0] if '-' in filename else "Unknown"
        
        # Read all lines from the file with encoding fallbacks
        lines = _read_text_with_fallback(file_path)

        if not lines:
            raise ValueError(f"File {file_path} is empty.")

        non_empty_lines = [line for line in lines if line.strip()]

        # Detect simplified BQ export format (TSV with header row)
        header_line_index = None
        for idx, line in enumerate(non_empty_lines[:10]):
            if "\t" in line and "Table_Name" in line and "Table_field" in line:
                header_line_index = idx
                break

        if header_line_index is not None:
            header_parts = [h.strip() for h in non_empty_lines[header_line_index].split("\t")]
            header_map = {name: i for i, name in enumerate(header_parts) if name}

            required_headers = {
                "Table_Name",
                "Table_Short_Description",
                "Table_field",
                "Field_Short_Description",
                "Data_Type",
                "Key",
            }
            if not required_headers.issubset(header_map.keys()):
                missing = sorted(required_headers - set(header_map.keys()))
                raise ValueError(f"Missing required headers in simplified format: {', '.join(missing)}")

            data_lines = non_empty_lines[header_line_index + 1 :]
            columns = []
            table_name = None
            table_description = None

            for line in data_lines:
                parts = line.split("\t")
                if len(parts) < len(header_parts):
                    continue

                row_table_name = parts[header_map["Table_Name"]].strip()
                row_table_desc = parts[header_map["Table_Short_Description"]].strip()

                if not table_name and row_table_name:
                    table_name = row_table_name
                if not table_description and row_table_desc:
                    table_description = row_table_desc

                field_name = parts[header_map["Table_field"]].strip()
                description = parts[header_map["Field_Short_Description"]].strip()
                data_type = parts[header_map["Data_Type"]].strip()
                key_marker = parts[header_map["Key"]].strip()

                if not field_name or field_name == "Table_field":
                    continue

                column = {
                    "name": field_name,
                    "description": description,
                    "data_type": data_type,
                    "is_key": "True" if key_marker == "X" else "False"
                }
                columns.append(column)

            if not table_name:
                raise ValueError("Could not find table name in simplified format")

            if table_description is None:
                table_description = ""

            if not columns:
                raise ValueError("No field definitions found in simplified format")

            result = {
                "Banner": banner_name,
                "Table Name": table_name,
                "Table Short Description": table_description,
                "Columns": columns
            }

            if output_file:
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(result, f, indent=4, ensure_ascii=False)

            return result
        
        # Validate file has minimum required lines
        if len(lines) < 5:
            raise ValueError(f"File {file_path} is too short. Expected at least 5 lines.")
        
        # Find the line with actual table name and description
        table_name = None
        table_description = None
        table_info_line_index = None
        
        for i in range(3, min(len(lines), 10)):
            line = lines[i]
            if line.strip():
                parts = line.split('\t')
                if len(parts) >= 3:
                    table_name = parts[1].strip()
                    table_description = parts[2].strip()
                    table_info_line_index = i
                    break
        
        if not table_name:
            raise ValueError("Could not find table name and description in file")
        
        # Parse field definitions starting from the line after table info
        columns = []
        for i in range(table_info_line_index + 1, len(lines)):
            line = lines[i]
            
            if not line.strip():
                continue
            
            parts = line.split('\t')
            
            if len(parts) < 4:
                continue
            
            field_name = parts[1].strip() if len(parts) > 1 else ""
            description = parts[3].strip() if len(parts) > 3 else ""
            data_type = parts[19].strip() if len(parts) > 19 else ""
            key_marker = parts[12].strip() if len(parts) > 12 else ""
            
            if not field_name or field_name in ['Table field', '']:
                continue
            
            column = {
                "name": field_name,
                "description": description,
                "data_type": data_type,
                "is_key": "True" if key_marker == 'X' else "False"
            }
            columns.append(column)
        
        if not columns:
            raise ValueError("No field definitions found in file")
        
        # Build final JSON structure with banner information
        result = {
            "Banner": banner_name,
            "Table Name": table_name,
            "Table Short Description": table_description,
            "Columns": columns
        }
        
        # Save to file if output_file is specified
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=4, ensure_ascii=False)
            # print(f"✅ JSON saved to: {output_file}")
        
        return result
    
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except Exception as e:
        raise Exception(f"Error parsing file {file_path}: {str(e)}")