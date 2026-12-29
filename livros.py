import sqlite3

DB_NAME = "library.db"

# Adicionar novas funcionalidades (ex: adicionar uma forma de editar titulo, autor e ano dos livros, registrar quem pegou o livro emprestado, data de devolução ou categorias)
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Cria a tabela se não existir."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                year INTEGER,
                available INTEGER NOT NULL DEFAULT 1
            )
        """)


# --- CRIAR ---
def add_book(title: str, author: str, year: int) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
            (title, author, year),
        )
        return cursor.lastrowid


# --- LER ---
def get_all_books():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM books").fetchall()
        return [dict(row) for row in rows]


def search_books(keyword: str):
    with get_connection() as conn:
        query = f"%{keyword}%"
        rows = conn.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ?",
            (query, query),
        ).fetchall()
        return [dict(row) for row in rows]


# --- ATUALIZAR ---
def update_availability(book_id: int, available: bool) -> bool:
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE books SET available = ? WHERE id = ?",
            (int(available), book_id),
        )
        return cursor.rowcount > 0


# --- DELETAR ---
def delete_book(book_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
        return cursor.rowcount > 0


# --- INTERFACE ---
def print_books(books: list):
    if not books:
        print("Não foram encontrados livros.")
        return
    print("\nID | Título | Autor | Ano | Status")
    print("-" * 55)
    for b in books:
        status = "Disponível" if b["available"] else "Emprestado"
        print(f"{b['id']} | {b['title']} | {b['author']} | {b['year']} | {status}")


def menu():
    init_db()
    while True:
        print("\n=== BIBLIOTECA ===")
        print("1. Adicionar Livro")
        print("2. Ver Estante")
        print("3. Procurar Livro")
        print("4. Emprestar / Devolução")
        print("5. Excluir Livro")
        print("0. Sair")

        choice = input("\nEscolha uma opção: ").strip()

        if choice == "1":
            title = input("Título: ").strip()
            author = input("Autor: ").strip()
            try:
                year = int(input("Ano: ").strip())
                book_id = add_book(title, author, year)
                print(f"Livro adicionado com ID {book_id}.")
            except ValueError:
                print("Ano inválido. Digite um número, por favor.")

        elif choice == "2":
            print_books(get_all_books())

        elif choice == "3":
            keyword = input("Procure por título ou autor: ").strip()
            print_books(search_books(keyword))

        elif choice == "4":
            try:
                book_id = int(input("Digite o ID do Livro: ").strip())
                action = (input("Digite 'e' para Emprestado ou 'd' para Devolução: ").strip().lower())
                if action == "e":
                    success = update_availability(book_id, available=False)
                elif action == "d":
                    success = update_availability(book_id, available=True)
                else:
                    print("Ação inválida.")
                    continue

                if success:
                    print("Status do livro foi atualizado.")
                else:
                    print("ID do livro não foi encontrado.")
            except ValueError:
                print("ID inválido. Digite um número, por favor.")

        elif choice == "5":
            try:
                book_id = int(input("Digite o ID do Livro para deletar: ").strip())
                if delete_book(book_id):
                    print("Livro foi deletado.")
                else:
                    print("ID do Livro não foi encontrado.")
            except ValueError:
                print("ID inválido. Digite um número, por favor.")

        elif choice == "0":
            print("Adeus!")
            break

        else:
            print("Opção inválida. Por favor, escolha 0-5.")


if __name__ == "__main__":
    menu()