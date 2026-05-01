import csv
import json
import psycopg2
import psycopg2.extras
from connect import get_connection


# печать контактов в удобном виде
def print_contacts(rows):
    if not rows:
        print("No contacts found")
        return

    for row in rows:
        print("-" * 60)
        print("ID:", row.get("id", row.get("contact_id")))
        print("Name:", row.get("name", row.get("contact_name")))
        print("Email:", row.get("email"))
        print("Birthday:", row.get("birthday"))
        print("Group:", row.get("group_name"))
        print("Phones:", row.get("phones", row.get("phone")))

        if row.get("phone_type"):
            print("Type:", row.get("phone_type"))

        print("Date added:", row.get("date_added"))

    print("-" * 60)


# получение id группы
# если такой группы нет, она создается
def get_group_id(conn, group_name):
    if group_name == "":
        group_name = "Other"

    cur = conn.cursor()

    cur.execute(
        "INSERT INTO groups (name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
        (group_name,)
    )

    cur.execute(
        "SELECT id FROM groups WHERE name = %s",
        (group_name,)
    )

    group_id = cur.fetchone()[0]

    cur.close()
    return group_id


# показать все контакты
def show_all_contacts():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("""
        SELECT c.id,
               c.name,
               c.email,
               c.birthday,
               g.name AS group_name,
               c.date_added,
               COALESCE(string_agg(p.phone || ' [' || p.type || ']', ', '), '-') AS phones
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        LEFT JOIN phones p ON p.contact_id = c.id
        GROUP BY c.id, c.name, c.email, c.birthday, g.name, c.date_added
        ORDER BY c.id
    """)

    rows = cur.fetchall()
    print_contacts(rows)

    cur.close()
    conn.close()


# добавить новый контакт
def add_contact():
    name = input("Name: ")
    email = input("Email: ")
    birthday = input("Birthday YYYY-MM-DD: ")
    group_name = input("Group: ")
    phone = input("Phone: ")
    phone_type = input("Type home/work/mobile: ")

    if birthday == "":
        birthday = None

    if phone_type == "":
        phone_type = "mobile"

    conn = get_connection()

    try:
        cur = conn.cursor()

        # получение id группы
        group_id = get_group_id(conn, group_name)

        # добавление контакт в contacts
        cur.execute("""
            INSERT INTO contacts (name, email, birthday, group_id)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """, (name, email, birthday, group_id))

        contact_id = cur.fetchone()[0]

        # номер, добавение его в phones
        if phone != "":
            cur.execute("""
                INSERT INTO phones (contact_id, phone, type)
                VALUES (%s, %s, %s)
                ON CONFLICT (contact_id, phone) DO NOTHING
            """, (contact_id, phone, phone_type))

        conn.commit()
        print("Contact added")

    except Exception as error:
        conn.rollback()
        print(error)

    finally:
        cur.close()
        conn.close()


# добавить номер существующему контакту
# процедура add_phone из procedures.sql
def add_phone_console():
    name = input("Contact name: ")
    phone = input("New phone: ")
    phone_type = input("Type home/work/mobile: ")

    if phone_type == "":
        phone_type = "mobile"

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("CALL add_phone(%s, %s, %s)", (name, phone, phone_type))
        conn.commit()
        print("Done")
    except Exception as error:
        conn.rollback()
        print(error)
    finally:
        cur.close()
        conn.close()


# процедура move_to_group из procedures.sql
def move_to_group_console():
    name = input("Contact name: ")
    group_name = input("New group: ")

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("CALL move_to_group(%s, %s)", (name, group_name))
        conn.commit()
        print("Done")
    except Exception as error:
        conn.rollback()
        print(error)
    finally:
        cur.close()
        conn.close()


# Общий поиск по контактам
# search_contacts из procedures.sql
def search_console():
    query = input("Search: ")

    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("SELECT * FROM search_contacts(%s)", (query,))

    rows = cur.fetchall()
    print_contacts(rows)

    cur.close()
    conn.close()


# поиск по email
def search_by_email():
    email = input("Email search: ")

    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("""
        SELECT c.id,
               c.name,
               c.email,
               c.birthday,
               g.name AS group_name,
               c.date_added,
               COALESCE(string_agg(p.phone || ' [' || p.type || ']', ', '), '-') AS phones
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        LEFT JOIN phones p ON p.contact_id = c.id
        WHERE c.email ILIKE %s
        GROUP BY c.id, c.name, c.email, c.birthday, g.name, c.date_added
        ORDER BY c.name
    """, ("%" + email + "%",))

    rows = cur.fetchall()
    print_contacts(rows)

    cur.close()
    conn.close()


# фильтр по группе
def filter_by_group():
    group_name = input("Group: ")

    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("""
        SELECT c.id,
               c.name,
               c.email,
               c.birthday,
               g.name AS group_name,
               c.date_added,
               COALESCE(string_agg(p.phone || ' [' || p.type || ']', ', '), '-') AS phones
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        LEFT JOIN phones p ON p.contact_id = c.id
        WHERE g.name = %s
        GROUP BY c.id, c.name, c.email, c.birthday, g.name, c.date_added
        ORDER BY c.name
    """, (group_name,))

    rows = cur.fetchall()
    print_contacts(rows)

    cur.close()
    conn.close()


# сортировка контактов
def sort_contacts():
    print("1. Sort by name")
    print("2. Sort by birthday")
    print("3. Sort by date added")

    choice = input("Choose: ")

    fields = {
        "1": "c.name",
        "2": "c.birthday",
        "3": "c.date_added"
    }

    order_field = fields.get(choice)

    if not order_field:
        print("Wrong choice")
        return

    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    query = f"""
        SELECT c.id,
               c.name,
               c.email,
               c.birthday,
               g.name AS group_name,
               c.date_added,
               COALESCE(string_agg(p.phone || ' [' || p.type || ']', ', '), '-') AS phones
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        LEFT JOIN phones p ON p.contact_id = c.id
        GROUP BY c.id, c.name, c.email, c.birthday, g.name, c.date_added
        ORDER BY {order_field}
    """

    cur.execute(query)

    rows = cur.fetchall()
    print_contacts(rows)

    cur.close()
    conn.close()


# постраничный вывод контактов
def pagination():
    page = 0
    limit = 5

    while True:
        offset = page * limit

        conn = get_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        cur.execute("""
            SELECT c.id,
                   c.name,
                   c.email,
                   c.birthday,
                   g.name AS group_name,
                   c.date_added,
                   COALESCE(string_agg(p.phone || ' [' || p.type || ']', ', '), '-') AS phones
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            LEFT JOIN phones p ON p.contact_id = c.id
            GROUP BY c.id, c.name, c.email, c.birthday, g.name, c.date_added
            ORDER BY c.id
            LIMIT %s OFFSET %s
        """, (limit, offset))

        rows = cur.fetchall()
        print_contacts(rows)

        cur.close()
        conn.close()

        command = input("next/prev/quit: ")

        if command == "next":
            page += 1
        elif command == "prev":
            if page > 0:
                page -= 1
        elif command == "quit":
            break
        else:
            print("Wrong command")


# экспорт контактов в JSON
def export_to_json():
    filename = input("JSON filename: ")

    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("""
        SELECT c.id,
               c.name,
               c.email,
               c.birthday,
               g.name AS group_name,
               c.date_added
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        ORDER BY c.id
    """)

    contacts = cur.fetchall()
    result = []

    for contact in contacts:
        cur.execute("""
            SELECT phone, type
            FROM phones
            WHERE contact_id = %s
            ORDER BY id
        """, (contact["id"],))

        phones = cur.fetchall()

        item = {
            "name": contact["name"],
            "email": contact["email"],
            "birthday": str(contact["birthday"]) if contact["birthday"] else None,
            "group": contact["group_name"],
            "date_added": str(contact["date_added"]) if contact["date_added"] else None,
            "phones": [dict(phone) for phone in phones]
        }

        result.append(item)

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    cur.close()
    conn.close()

    print("Exported to", filename)


# импорт контактов из JSON
# если контакт уже есть, пользователь выбирает skip или overwrite
def import_from_json():
    filename = input("JSON filename: ")

    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)

    conn = get_connection()
    cur = conn.cursor()

    try:
        for item in data:
            name = item.get("name")
            email = item.get("email")
            birthday = item.get("birthday")
            group_name = item.get("group", "Other")
            phones = item.get("phones", [])

            group_id = get_group_id(conn, group_name)

            cur.execute("SELECT id FROM contacts WHERE name = %s", (name,))
            existing = cur.fetchone()

            if existing:
                answer = input(f"{name} already exists. skip/overwrite: ")

                if answer == "skip":
                    continue

                if answer == "overwrite":
                    contact_id = existing[0]

                    cur.execute("""
                        UPDATE contacts
                        SET email = %s, birthday = %s, group_id = %s
                        WHERE id = %s
                    """, (email, birthday, group_id, contact_id))

                    cur.execute("DELETE FROM phones WHERE contact_id = %s", (contact_id,))
                else:
                    continue
            else:
                cur.execute("""
                    INSERT INTO contacts (name, email, birthday, group_id)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                """, (name, email, birthday, group_id))

                contact_id = cur.fetchone()[0]

            for phone_item in phones:
                cur.execute("""
                    INSERT INTO phones (contact_id, phone, type)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (contact_id, phone) DO NOTHING
                """, (contact_id, phone_item.get("phone"), phone_item.get("type")))

        conn.commit()
        print("Imported from JSON")

    except Exception as error:
        conn.rollback()
        print(error)

    finally:
        cur.close()
        conn.close()


# импорт контактов из CSV
def import_from_csv():
    filename = input("CSV filename: ")

    conn = get_connection()
    cur = conn.cursor()

    try:
        with open(filename, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                name = row["name"]
                email = row["email"]
                birthday = row["birthday"] if row["birthday"] else None
                group_name = row["group"]
                phone = row["phone"]
                phone_type = row["type"]

                group_id = get_group_id(conn, group_name)

                cur.execute("""
                    INSERT INTO contacts (name, email, birthday, group_id)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (name)
                    DO UPDATE SET email = EXCLUDED.email,
                                  birthday = EXCLUDED.birthday,
                                  group_id = EXCLUDED.group_id
                    RETURNING id
                """, (name, email, birthday, group_id))

                contact_id = cur.fetchone()[0]

                if phone != "":
                    cur.execute("""
                        INSERT INTO phones (contact_id, phone, type)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (contact_id, phone) DO NOTHING
                    """, (contact_id, phone, phone_type))

        conn.commit()
        print("Imported from CSV")

    except Exception as error:
        conn.rollback()
        print(error)

    finally:
        cur.close()
        conn.close()


# главное меню программы
def menu():
    while True:
        print()
        print("PHONEBOOK")
        print("1. Show all contacts")
        print("2. Add contact")
        print("3. Add phone")
        print("4. Move contact to group")
        print("5. Search contacts")
        print("6. Search by email")
        print("7. Filter by group")
        print("8. Sort contacts")
        print("9. Pagination")
        print("10. Export to JSON")
        print("11. Import from JSON")
        print("12. Import from CSV")
        print("0. Exit")

        choice = input("Choose: ")

        if choice == "1":
            show_all_contacts()
        elif choice == "2":
            add_contact()
        elif choice == "3":
            add_phone_console()
        elif choice == "4":
            move_to_group_console()
        elif choice == "5":
            search_console()
        elif choice == "6":
            search_by_email()
        elif choice == "7":
            filter_by_group()
        elif choice == "8":
            sort_contacts()
        elif choice == "9":
            pagination()
        elif choice == "10":
            export_to_json()
        elif choice == "11":
            import_from_json()
        elif choice == "12":
            import_from_csv()
        elif choice == "0":
            break
        else:
            print("Wrong choice")


if __name__ == "__main__":
    menu()