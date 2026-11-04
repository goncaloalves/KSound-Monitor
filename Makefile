.PHONY: build-pyinstaller run test lint clean

# Build standalone executable with PyInstaller
build-pyinstaller:
	bash ./packaging/pyinstaller/build.sh

# Run from source (uses venv if available)
run:
	./run.sh

# Run tests
test:
	python -m unittest discover -s tests -v

# Lint with ruff
lint:
	ruff check src/ tests/

# Remove build artifacts
clean:
	rm -rf build/ dist/ *.egg-info/
