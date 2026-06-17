__artifacts_v2__ = {
    "googleMaps": {
        "name": "Google Maps Location",
        "description": "Extracts Google Maps location state from com.google.Maps.plist",
        "author": "@OpenAI",
        "creation_date": "2026-06-16",
        "last_update_date": "2026-06-16",
        "requirements": "none",
        "category": "Locations",
        "notes": "Parses Google Maps preference blobs for last-known location and burst coordinates.",
        "paths": ('*/Containers/Data/Application/*/Library/Preferences/com.google.Maps.plist',),
        "output_types": "standard",
        "artifact_icon": "map-pin"
    }
}

import io
import nska_deserialize as nd

from scripts.artifact_report import ArtifactHtmlReport
from scripts.ilapfuncs import (
    artifact_processor,
    convert_cocoa_core_data_ts_to_utc,
    get_file_path,
    get_plist_file_content,
    logfunc,
    tsv,
    timeline,
)


def _decode_nskeyed_archive(blob):
    if not blob:
        return {}

    try:
        decoded = nd.deserialize_plist(io.BytesIO(blob))
        return decoded if isinstance(decoded, dict) else {}
    except Exception:
        return {}


def _decode_location(blob):
    location = _decode_nskeyed_archive(blob)
    if not location:
        return {}

    return {
        'latitude': location.get('kCLLocationCodingKeyCoordinateLatitude', ''),
        'longitude': location.get('kCLLocationCodingKeyCoordinateLongitude', ''),
        'timestamp': convert_cocoa_core_data_ts_to_utc(location.get('kCLLocationCodingKeyTimestamp', '')),
        'altitude': location.get('kCLLocationCodingKeyAltitude', ''),
        'horizontal_accuracy': location.get('kCLLocationCodingKeyHorizontalAccuracy', ''),
        'vertical_accuracy': location.get('kCLLocationCodingKeyVerticalAccuracy', ''),
        'speed': location.get('kCLLocationCodingKeySpeed', ''),
        'course': location.get('kCLLocationCodingKeyCourse', ''),
        'floor': location.get('kCLLocationCodingKeyFloor', ''),
        'integrity': location.get('kCLLocationCodingKeyIntegrity', ''),
    }


@artifact_processor
def googleMaps(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "com.google.Maps.plist")
    data_list = []

    if not source_path:
        return (), [], ''

    plist = get_plist_file_content(source_path)
    if not plist or not isinstance(plist, dict):
        return (), [], ''

    location_services_enabled = plist.get('kAZDefaultKeyGoogleLocationServicesEnabled', '')
    search_count = plist.get('kAZDefaultKeySearchCount', '')
    directions_search_count = plist.get('kAZDefaultKeyDrivingAndTransitDirectionsSearchCount', '')
    directions_online_search_count = plist.get('kAZDefaultKeyDrivingAndTransitDirectionsOnlineSearchCount', '')
    last_burst_latitude = plist.get('kDefaultKeyGLSReportingLastBurstLocationLatitude', '')
    last_burst_longitude = plist.get('kDefaultKeyGLSReportingLastBurstLocationLongitude', '')

    last_location = _decode_location(plist.get('kAZDefaultKeyLastLocation', b''))
    if last_location:
        data_list.append((
            'Last Location',
            last_location.get('timestamp', ''),
            last_location.get('latitude', ''),
            last_location.get('longitude', ''),
            last_location.get('altitude', ''),
            last_location.get('horizontal_accuracy', ''),
            last_location.get('vertical_accuracy', ''),
            last_location.get('speed', ''),
            last_location.get('course', ''),
            last_location.get('floor', ''),
            last_location.get('integrity', ''),
            location_services_enabled,
            search_count,
            directions_search_count,
            directions_online_search_count,
            source_path,
        ))

    if last_burst_latitude != '' or last_burst_longitude != '':
        data_list.append((
            'Last Burst Location',
            '',
            last_burst_latitude,
            last_burst_longitude,
            '',
            '',
            '',
            '',
            '',
            '',
            '',
            location_services_enabled,
            search_count,
            directions_search_count,
            directions_online_search_count,
            source_path,
        ))

    if not data_list:
        logfunc(f'No Google Maps location data found in {source_path}')
        return (), [], source_path

    data_headers = (
        'Record Type',
        ('Timestamp', 'datetime'),
        'Latitude',
        'Longitude',
        'Altitude',
        'Horizontal Accuracy',
        'Vertical Accuracy',
        'Speed',
        'Course',
        'Floor',
        'Integrity',
        'Google Location Services Enabled',
        'Search Count',
        'Driving & Transit Searches',
        'Driving & Transit Online Searches',
        'Source File',
    )

    report = ArtifactHtmlReport('Google Maps Location')
    report.start_artifact_report(context.get_report_folder(), 'Google_Maps_Location')
    report.add_script()
    report.write_artifact_data_table(data_headers, data_list, source_path)
    report.end_artifact_report()

    tsv(context.get_report_folder(), data_headers, data_list, 'Google_Maps_Location')
    timeline(context.get_report_folder(), 'Google Maps Location', data_list, data_headers)

    return data_headers, data_list, source_path
