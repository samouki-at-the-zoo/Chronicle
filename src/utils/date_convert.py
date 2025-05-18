from datetime import datetime


def convert_datetime_to_iso(datetime_str):
    parts = datetime_str.split()
    date_part_str = " ".join(parts[1:4])

    dt_object_for_date = datetime.strptime(date_part_str, "%d %B %Y")

    date_object = dt_object_for_date.date()

    return date_object.isoformat()
