""" See notes below """
import sqlite3

__artifacts_v2__ = {
    "photos_migration": {
        "name": "Migrations",
        "description": "Parses migration records from photos.sqlite database",
        "author": "@JohnHyla",
        'creation_date': '2023-08-01',
        'last_update_date': '2025-10-07',
        "requirements": "none",
        "category": "OS Updates",
        "notes": "Parses migration records found in the Photos.sqlite database. May assist in determining history of "
                 "iOS versions history Based on SQL Queries written by Scott Koenig https://theforensicscooter.com/",
        "paths": ('*/PhotoData/Photos.sqlite*',),
        "output_types": "standard",
        'artifact_icon': "chevrons-up"
    }
}

from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, \
    convert_cocoa_core_data_ts_to_utc, logfunc, log_caught_error, open_sqlite_db_readonly


def _table_exists(db, table_name):
    cursor = db.cursor()
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name = ?",
        (table_name,),
    )
    return cursor.fetchone() is not None


def _get_table_columns(db, table_name):
    cursor = db.cursor()
    cursor.execute(f"PRAGMA table_info('{table_name}')")
    return {row[1] for row in cursor.fetchall()}


def _build_migration_select(table_name, table_columns):
    select_parts = [
        f"{table_name}.Z_PK AS 'zMigrationHistory-zPK'" if 'Z_PK' in table_columns else "NULL AS 'zMigrationHistory-zPK'",
        f"{table_name}.Z_ENT AS 'zMigrationHistory-zENT'" if 'Z_ENT' in table_columns else "NULL AS 'zMigrationHistory-zENT'",
        f"{table_name}.Z_OPT AS 'zMigrationHistory-zOPT'" if 'Z_OPT' in table_columns else "NULL AS 'zMigrationHistory-zOPT'",
        f"{table_name}.ZMIGRATIONDATE" if 'ZMIGRATIONDATE' in table_columns else "NULL AS ZMIGRATIONDATE",
        f"{table_name}.ZINDEX AS 'zMigrationHistory-Index'" if 'ZINDEX' in table_columns else "NULL AS 'zMigrationHistory-Index'",
        f"{table_name}.ZMIGRATIONTYPE" if 'ZMIGRATIONTYPE' in table_columns else "NULL AS ZMIGRATIONTYPE",
        f"{table_name}.ZFORCEREBUILDREASON AS 'zMigrationHistory-Force Rebuild Reason'"
        if 'ZFORCEREBUILDREASON' in table_columns else "NULL AS 'zMigrationHistory-Force Rebuild Reason'",
        f"{table_name}.ZSOURCEMODELVERSION AS 'zMigrationHistory-Source Model Version'"
        if 'ZSOURCEMODELVERSION' in table_columns else "NULL AS 'zMigrationHistory-Source Model Version'",
        f"{table_name}.ZMODELVERSION AS 'zMigrationHistory-Model Version'"
        if 'ZMODELVERSION' in table_columns else "NULL AS 'zMigrationHistory-Model Version'",
        f"{table_name}.ZOSVERSION AS 'zMigrationHistory-OSVersion-BuildfromDB'"
        if 'ZOSVERSION' in table_columns else "NULL AS 'zMigrationHistory-OSVersion-BuildfromDB'",
        f"{table_name}.ZORIGIN AS 'zMigrationHistory-Origin'"
        if 'ZORIGIN' in table_columns else "NULL AS 'zMigrationHistory-Origin'",
        f"{table_name}.ZSTOREUUID AS 'zMigrationHistory-Store UUID'"
        if 'ZSTOREUUID' in table_columns else "NULL AS 'zMigrationHistory-Store UUID'",
        f"{table_name}.ZGLOBALKEYVALUES AS 'zMigrationHistory-Global Key Values/HEX'"
        if 'ZGLOBALKEYVALUES' in table_columns else "NULL AS 'zMigrationHistory-Global Key Values/HEX'",
    ]
    return f"SELECT {', '.join(select_parts)} FROM {table_name}"


def _fetch_rows_by_rowid_range(db, table_name, query_base, start_rowid, end_rowid):
    cursor = db.cursor()
    query = f"{query_base} WHERE {table_name}.rowid BETWEEN ? AND ? ORDER BY {table_name}.ZMIGRATIONDATE"
    try:
        cursor.execute(query, (start_rowid, end_rowid))
        return cursor.fetchall()
    except sqlite3.DatabaseError:
        if start_rowid >= end_rowid:
            return []
        mid = (start_rowid + end_rowid) // 2
        left_rows = _fetch_rows_by_rowid_range(db, table_name, query_base, start_rowid, mid)
        right_rows = _fetch_rows_by_rowid_range(db, table_name, query_base, mid + 1, end_rowid)
        return left_rows + right_rows


def _salvage_rows(db, table_name):
    cursor = db.cursor()
    cursor.execute(f"SELECT MIN(rowid), MAX(rowid) FROM {table_name}")
    min_rowid, max_rowid = cursor.fetchone()
    if min_rowid is None or max_rowid is None:
        return []
    query_base = _build_migration_select(table_name, _get_table_columns(db, table_name))
    return _fetch_rows_by_rowid_range(db, table_name, query_base, min_rowid, max_rowid)


@artifact_processor
def photos_migration(context):
    """ See artifact description """
    data_source = get_file_path(context.get_files_found(), "Photos.sqlite")
    data_list = []

    query = """
        SELECT zMigrationHistory.Z_PK AS 'zMigrationHistory-zPK',
          zMigrationHistory.Z_ENT AS 'zMigrationHistory-zENT',
          zMigrationHistory.Z_OPT AS 'zMigrationHistory-zOPT',
          zMigrationHistory.ZMIGRATIONDATE,
          zMigrationHistory.ZINDEX AS 'zMigrationHistory-Index',
          CASE zMigrationHistory.ZMIGRATIONTYPE
            WHEN 0 THEN '0 - StillTesting'
            WHEN 1 THEN '1 - StillTesting'
            WHEN 2 THEN '2 - OS Update'
            WHEN 3 THEN '3 - OS History Start/Factory Reset'
            ELSE 'Unknown-New-Value!: ' || zMigrationHistory.ZMIGRATIONTYPE || ''
          END AS 'zMigrationHistory-Migration Type',
          zMigrationHistory.ZFORCEREBUILDREASON AS 'zMigrationHistory-Force Rebuild Reason',
          zMigrationHistory.ZSOURCEMODELVERSION AS 'zMigrationHistory-Source Model Version',
          zMigrationHistory.ZMODELVERSION AS 'zMigrationHistory-Model Version',
          zMigrationHistory.ZOSVERSION AS 'zMigrationHistory-OSVersion-BuildfromDB',
          zMigrationHistory.ZORIGIN AS 'zMigrationHistory-Origin',
          zMigrationHistory.ZSTOREUUID AS 'zMigrationHistory-Store UUID',
          zMigrationHistory.ZGLOBALKEYVALUES AS 'zMigrationHistory-Global Key Values/HEX'
        FROM ZMIGRATIONHISTORY zMigrationHistory
        ORDER BY zMigrationHistory.ZMIGRATIONDATE
    """

    data_headers = (
        ('Timestamp', 'datetime'), 'Migration Index', 'Type', 'Force Rebuild Reason',
        'Source Model Version', 'Model Version', 'OS Build', 'OS Version', 'Origin',
        'Store UUID')

    try:
        db_records = get_sqlite_db_records(data_source, query)
    except sqlite3.DatabaseError as ex:
        logfunc(f'Error reading Photos migration database: {data_source}')
        logfunc(f'Error was {ex}')
        log_caught_error(f'photos_migration database error for {data_source}', str(ex))
        db_records = []
    salvage_used = False

    if not db_records:
        try:
            db = open_sqlite_db_readonly(data_source)
            if db and _table_exists(db, 'ZMIGRATIONHISTORY'):
                db_records = _salvage_rows(db, 'ZMIGRATIONHISTORY')
                salvage_used = bool(db_records)
        except sqlite3.DatabaseError as ex:
            logfunc(f'Error reading Photos migration database: {data_source}')
            logfunc(f'Error was {ex}')
            log_caught_error(f'photos_migration database error for {data_source}', str(ex))
            db_records = []

    for record in db_records:
        os_version = context.get_apple_os_version(record[9])
        timestamp = convert_cocoa_core_data_ts_to_utc(record[3])

        data_list.append((timestamp, record[4], record[5], record[6], record[7],
                          record[8], record[9], os_version, record[10], record[11]))

    if salvage_used:
        logfunc(f'Recovered {len(data_list)} migration rows from a malformed Photos.sqlite copy: {data_source}')

    return data_headers, data_list, data_source
