
#!/bin/bash

PASS=0
FAIL=0

for file in tests/*.yaml; do
    echo "=================================="
    echo "Testing: $file"

    if python3 validate.py "$file" > /tmp/test-output.txt 2>&1; then
        cat /tmp/test-output.txt

        if [[ "$file" == "tests/good.yaml" ]]; then
            echo "RESULT: PASS (valid file accepted)"
            PASS=$((PASS + 1))
        else
            echo "RESULT: FAIL (invalid file was accepted)"
            FAIL=$((FAIL + 1))
        fi
    else
        cat /tmp/test-output.txt

        if [[ "$file" == "tests/good.yaml" ]]; then
            echo "RESULT: FAIL (valid file was rejected)"
            FAIL=$((FAIL + 1))
        else
            echo "RESULT: PASS (invalid file rejected)"
            PASS=$((PASS + 1))
        fi
    fi
done

echo "=================================="
echo "Tests passed: $PASS"
echo "Tests failed: $FAIL"

if [ "$FAIL" -ne 0 ]; then
    exit 1
fi
