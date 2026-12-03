from vista.menus import menu_inicio


def main():
    try:
        menu_inicio()
    except ConnectionError as error_bd:
        print(f"\nError de conexión con MySQL: {error_bd}")
    except KeyboardInterrupt:
        print("\nPrograma finalizado por el usuario.")


if __name__ == "__main__":
    main()