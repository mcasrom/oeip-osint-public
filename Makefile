.PHONY: build public test all

build:
	python3 scripts/build_web.py

public: build
	python3 scripts/make_public_web.py

test:
	python3 -m unittest discover -s tests -q

all: public test

# Los PDF, XLSX, ZIP y microdatos originales no se redistribuyen.
# Para reconstruir desde cero hay que colocarlos en data/raw/ con los
# nombres y SHA-256 de los manifiestos.
