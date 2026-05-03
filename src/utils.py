# Funções auxiliares para extração de informações de e-mails e nomes de arquivos, usando regex.

from pathlib import Path
import re

def extract_branch_name_from_email(email_text: str) -> str:
	"""
	Extract the branch name from the manager email signature.
	"""
	lines = email_text.splitlines()

	for line in lines:
		clean_line = line.strip()

		if "gerente" not in clean_line.lower():
			continue

		match = re.search(r"gerente.*?[-–—]\s*(.+)$", clean_line, flags=re.IGNORECASE)

		if match:
			branch_name = match.group(1).strip()

			if branch_name:
				return branch_name

def extract_branch_id_from_filename(file_path: str | Path) -> str:
	"""
	Extract the branch ID from a file name.
	"""
	file_name = Path(file_path).name

	match = re.search(r"(F\d{3})", file_name)
	
	return match.group(1)