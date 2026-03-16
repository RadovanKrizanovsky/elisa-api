# Default values
.DEFAULT_GOAL := svg
PUML_FILES=$(wildcard **/**.puml)
# TODO: fix spaces in filenames

ifneq (,$(findstring -notes,$(MAKECMDGOALS)))
	PLANTUML_ARGS+=-DDEFINE=SHOW_NOTES
endif

ifneq (,$(findstring -png,$(MAKECMDGOALS)))
	PLANTUML_ARGS+=-png
endif

svg:
	@for file in $(PUML_FILES); do \
		java -jar plantuml.jar -tsvg -DFILENAME="$${file%.puml}" $$file; \
	done

png:
	@for file in $(PUML_FILES); do \
		java -jar plantuml.jar -tpng -DFILENAME="$${file%.puml}" $$file; \
	done

svg-notes:
	@for file in $(PUML_FILES); do \
		echo "Base file: $$puml_file:"; \
		java -jar plantuml.jar -tsvg -DDEFINE=SHOW_NOTES -DFILENAME="$${file%.puml}" $$file; \
	done


png-notes:
	@for file in $(PUML_FILES); do \
		java -jar plantuml.jar -tpng -DDEFINE=SHOW_NOTES -DFILENAME="$${file%.puml}" $$file; \
	done





# Target to clean generated files
clean:
	@for puml_file in $(PUML_FILES); do \
		base_name=$$(basename "$$puml_file" .puml); \
		echo "Base file: $$base_name:"; \
		find . -type f -name "$${base_name}.*" ! -name "$${base_name}.puml" -exec echo "   Deleting: {}" \; -exec rm -f {} +; \
	done


# PHONY targets for custom options
.PHONY: -notes -png all clean
