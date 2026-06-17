__artifacts_v2__ = {
    "get_applePodcastsShows": {
        "name": "Apple Podcasts Shows",
        "description": "Extract Apple podcasts shows.",
        "author": "@stark4n6",
        "creation_date": "2021-07-21",
        "last_update_date": "2025-10-22",
        "requirements": "none",
        "category": "Apple Podcasts",
        "notes": "",
        "paths": ('*/MTLibrary.sqlite*'),
        "output_types": "standard"
    },
    "get_applePodcastsEpisodes": {
        "name": "Apple Podcasts Episodes",
        "description": "Extract Apple podcasts episodes.",
        "author": "@stark4n6",
        "creation_date": "2021-07-21",
        "last_update_date": "2025-10-22",
        "requirements": "none",
        "category": "Apple Podcasts",
        "notes": "",
        "paths": ('*/MTLibrary.sqlite*'),
        "output_types": "standard"
    }
}

from scripts.ilapfuncs import open_sqlite_db_readonly, convert_cocoa_core_data_ts_to_utc, artifact_processor, does_column_exist_in_db


def _build_select(file_found, table_name, columns):
    select_parts = [
        "ZADDEDDATE" if 'ZADDEDDATE' in columns else "NULL AS ZADDEDDATE",
        "ZLASTDATEPLAYED" if 'ZLASTDATEPLAYED' in columns else "NULL AS ZLASTDATEPLAYED",
        "ZUPDATEDDATE" if 'ZUPDATEDDATE' in columns else "NULL AS ZUPDATEDDATE",
        "ZDOWNLOADEDDATE" if 'ZDOWNLOADEDDATE' in columns else "NULL AS ZDOWNLOADEDDATE",
        "ZAUTHOR" if 'ZAUTHOR' in columns else "NULL AS ZAUTHOR",
        "ZTITLE" if 'ZTITLE' in columns else "NULL AS ZTITLE",
        "ZFEEDURL" if 'ZFEEDURL' in columns else "NULL AS ZFEEDURL",
        "ZITEMDESCRIPTION" if 'ZITEMDESCRIPTION' in columns else "NULL AS ZITEMDESCRIPTION",
        "ZWEBPAGEURL" if 'ZWEBPAGEURL' in columns else "NULL AS ZWEBPAGEURL",
    ]
    return f"SELECT {', '.join(select_parts)} FROM {table_name}"


def _build_episode_select(table_name, columns):
    select_parts = [
        "ZIMPORTDATE" if 'ZIMPORTDATE' in columns else "NULL AS ZIMPORTDATE",
        "ZMETADATATIMESTAMP" if 'ZMETADATATIMESTAMP' in columns else "NULL AS ZMETADATATIMESTAMP",
        "ZLASTDATEPLAYED" if 'ZLASTDATEPLAYED' in columns else "NULL AS ZLASTDATEPLAYED",
        "ZPLAYSTATELASTMODIFIEDDATE" if 'ZPLAYSTATELASTMODIFIEDDATE' in columns else "NULL AS ZPLAYSTATELASTMODIFIEDDATE",
        "ZDOWNLOADDATE" if 'ZDOWNLOADDATE' in columns else "NULL AS ZDOWNLOADDATE",
        "ZPLAYCOUNT" if 'ZPLAYCOUNT' in columns else "NULL AS ZPLAYCOUNT",
        "ZAUTHOR" if 'ZAUTHOR' in columns else "NULL AS ZAUTHOR",
        "ZTITLE" if 'ZTITLE' in columns else "NULL AS ZTITLE",
        "ZITUNESSUBTITLE" if 'ZITUNESSUBTITLE' in columns else "NULL AS ZITUNESSUBTITLE",
        "ZASSETURL" if 'ZASSETURL' in columns else "NULL AS ZASSETURL",
        "ZWEBPAGEURL" if 'ZWEBPAGEURL' in columns else "NULL AS ZWEBPAGEURL",
        "ZDURATION" if 'ZDURATION' in columns else "NULL AS ZDURATION",
        "ZBYTESIZE" if 'ZBYTESIZE' in columns else "NULL AS ZBYTESIZE",
        "ZPLAYSTATE" if 'ZPLAYSTATE' in columns else "NULL AS ZPLAYSTATE",
    ]
    return f"SELECT {', '.join(select_parts)} FROM {table_name}"

@artifact_processor
def get_applePodcastsShows(context):
    
    data_list = []
    data_headers = [
                ('Date Added', 'datetime'),
                ('Date Last Played', 'datetime'),
                ('Date Last Updated', 'datetime'),
                ('Date Downloaded', 'datetime'),
                'Author','Title',
                'Feed URL',
                'Description',
                'Web Page URL',
                'Source File']
    
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.sqlite'):
            continue # Skip all other files
    
        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        cursor.execute(_build_select(file_found, 'ZMTPODCAST', {row[1] for row in cursor.execute("PRAGMA table_info('ZMTPODCAST')")}))

        all_rows = cursor.fetchall()

        for row in all_rows:
            
            timestampadded = convert_cocoa_core_data_ts_to_utc(row[0])
            timestampdateplayed = convert_cocoa_core_data_ts_to_utc(row[1])
            timestampdupdate = convert_cocoa_core_data_ts_to_utc(row[2])
            timestampdowndate = convert_cocoa_core_data_ts_to_utc(row[3])
            
            data_list.append((timestampadded,timestampdateplayed,timestampdupdate,timestampdowndate,row[4],row[5],row[6],row[7],row[8], file_found))
    
    return data_headers, data_list, 'see Source File for more info'
        
@artifact_processor
def get_applePodcastsEpisodes(context):
    data_list = []
    data_headers = [
                ('Import Date', 'datetime'),
                ('Metadata Timestamp', 'datetime'),
                ('Date Last Played', 'datetime'),
                ('Play State Last Modified', 'datetime'),
                ('Download Date', 'datetime'),
                'Play Count',
                'Author',
                'Title',
                'Subtitle',
                'Asset URL',
                'Web Page URL',
                'Duration',
                'Size',
                'Play State',
                'Source File'] 
    
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.sqlite'):
            continue # Skip all other files
    
        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        cursor.execute(_build_episode_select('ZMTEPISODE', {row[1] for row in cursor.execute("PRAGMA table_info('ZMTEPISODE')")} ) + " ORDER by ZMETADATATIMESTAMP")

        all_rows = cursor.fetchall()
        
        for row in all_rows:
            
            timestampimport = convert_cocoa_core_data_ts_to_utc(row[0])
            timestampmeta = convert_cocoa_core_data_ts_to_utc(row[1])
            timestamplastplay = convert_cocoa_core_data_ts_to_utc(row[2])
            timestamplastmod = convert_cocoa_core_data_ts_to_utc(row[3])
            timestampdowndate = convert_cocoa_core_data_ts_to_utc(row[4])

            data_list.append((timestampimport,timestampmeta,timestamplastplay,timestamplastmod,timestampdowndate,row[5],row[6],row[7],row[8],row[9],row[10],row[11],row[12],row[13], file_found))
    
    return data_headers, data_list, 'see Source File for more info'
