import base64
import json
import sqlite3
import os
from packaging import version
from scripts.artifact_report import ArtifactHtmlReport
from scripts.ilapfuncs import logfunc, tsv, timeline, is_platform_windows, open_sqlite_db_readonly, does_table_exist_in_db


def get_geodApplications(files_found, report_folder, seeker, wrap_text, timezone_offset):
	file_found = None
	for file_found in files_found:
		file_found = str(file_found)
		
		if file_found.endswith('.db'):
			break
	
	if not file_found or not file_found.endswith('.db'):
		logfunc('No geodApplications database file found')
		return
	
	db = open_sqlite_db_readonly(file_found)
	cursor = db.cursor()
	
	if does_table_exist_in_db(file_found, 'mkcount'):
		query = "SELECT count_type, app_id, createtime FROM mkcount"
	elif does_table_exist_in_db(file_found, 'dailycounts'):
		query = "SELECT count_type, app_id, createtime FROM dailycounts"
	else:
		logfunc(f'No known geodApplications table found in {file_found}')
		db.close()
		return

	cursor.execute(query)

	all_rows = cursor.fetchall()
	
	usageentries = len(all_rows)
	data_list = []
	if usageentries > 0:
		for row in all_rows:
			data_list.append((row[2], row[0], row[1] ))
			description = ''
		report = ArtifactHtmlReport('Geolocation')
		report.start_artifact_report(report_folder, 'Applications', description)
		report.add_script()
		data_headers = ("Creation Time", "Count ID", "Application")
		report.write_artifact_data_table(data_headers, data_list, file_found, html_escape = False)
		report.end_artifact_report()

		tsvname = 'Geolocation Applications'
		tsv(report_folder, data_headers, data_list, tsvname)
		
		tlactivity = 'Geolocation Applications'
		timeline(report_folder, tlactivity, data_list, data_headers)

	else:
		logfunc('No data available for Geolocation Applications')

	db.close()
	return
	
__artifacts__ = {
    "geodapplications": (
        "Location",
        ('**/AP.db*'),
        get_geodApplications)
}
