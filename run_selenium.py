import io
import time
import unittest
from contextlib import redirect_stdout, redirect_stderr

from tests.test_pixelssuite_selenium import PixelSuiteSeleniumTests


class PrettyTextResult(unittest.TextTestResult):
    def startTest(self, test):
        super().startTest(test)
        print(f"[RUNNING] {test}")

    def addSuccess(self, test):
        super().addSuccess(test)
        print(f"[PASS]    {test}\n")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        print(f"[FAIL]    {test}\n")

    def addError(self, test, err):
        super().addError(test, err)
        print(f"[ERROR]   {test}\n")

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        print(f"[SKIP]    {test} - {reason}\n")


class PrettyTextRunner(unittest.TextTestRunner):
    resultclass = PrettyTextResult


def main():
    print("==============================================================")
    print("PixelsSuite Selenium Automation Test Run")
    print("==============================================================")
    print("Tests included:")
    print("1. Resize Image")
    print("2. Rotate Image")
    print("3. Flip Image")
    print("==============================================================\n")

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PixelSuiteSeleniumTests)
    stream = io.StringIO()
    start = time.time()
    with redirect_stdout(stream), redirect_stderr(stream):
        result = PrettyTextRunner(stream=stream, verbosity=0).run(suite)
    duration = time.time() - start

    output = stream.getvalue().strip()
    if output:
        print(output)

    print(f"Ran {result.testsRun} tests in {duration:.3f}s\n")
    print("OK" if result.wasSuccessful() else "FAILED")
    print("\n==============================================================")
    print("Execution Summary")
    print("==============================================================")
    print(f"Total tests : {result.testsRun}")
    print(f"Passed      : {result.testsRun - len(result.failures) - len(result.errors) - len(result.skipped)}")
    print(f"Failed      : {len(result.failures)}")
    print(f"Errors      : {len(result.errors)}")
    print(f"Skipped     : {len(result.skipped)}")
    print(f"Duration    : {duration:.2f} seconds")
    print("==============================================================")
    print(
        "FINAL STATUS: ALL TESTS PASSED"
        if result.wasSuccessful()
        else "FINAL STATUS: SOME TESTS FAILED"
    )


if __name__ == "__main__":
    main()
