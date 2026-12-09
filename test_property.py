from tools.property import (
    resolve_property,
    AddressClarificationError
)

tests = [
    ("72 W 108th St", "2C"),
    ("72 West 108th Street, Manhattan", None),
    ("72 W 108th St, Manhattan, NY 10025", None),
    ("72 W 108th St, Brooklyn", None),
    ("72 Fake Street, Manhattan", None),
    ("Manhattan", None)
]

for address, apartment in tests:

    print("\n" + "=" * 60)
    print("ADDRESS:", address)
    print("APARTMENT:", apartment)

    try:

        context = resolve_property(
            address,
            apartment
        )

        print(context.model_dump_json(indent=2))

    except AddressClarificationError as error:

        print("CLARIFICATION REQUIRED:", error)

        for candidate in error.candidates:

            print(
                candidate["address"],
                candidate["borough"],
                candidate["zip_code"]
            )

    except Exception as error:

        print("ERROR:", error)