import sys


def main():
    if "--license" in sys.argv:
        from test_license.test_license import start_app as start_license_test
        start_license_test()
    else:
        from testIS.testIS import start_app as start_validation
        start_validation()


if __name__ == "__main__":
    main()
