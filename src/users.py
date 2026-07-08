from dataclasses import dataclass

from db import get_conn


@dataclass
class User:
    id: int
    username: str
    role: str


def find_user_by_login_and_pass(username: str, password: str) -> User | None:
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, username, role, password
            FROM auth.users
            WHERE username = %s
        """,
            (username,),
        )
        row = cur.fetchone()

    if row is None:
        return None

    user_id, user_username, user_role, stored_hash = row

    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT crypt(%s, %s)
        """,
            (password, stored_hash),
        )
        result = cur.fetchone()

    if result is None:
        return None

    computed_hash = result[0]

    if computed_hash == stored_hash:
        return User(id=user_id, username=user_username, role=user_role)

    return None


def get_user(id_: int) -> User | None:
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, username, role
            FROM auth.users
            WHERE id = %s
        """,
            (id_,),
        )
        row = cur.fetchone()

    if row is None:
        return None

    return User(id=row[0], username=row[1], role=row[2])
