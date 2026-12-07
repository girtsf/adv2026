AS := nasm
ASFLAGS := -f bin
BINS := day1
BIN_FILES := $(patsubst %,bin/%,$(BINS))
DEPS := $(patsubst %,%.d,$(BIN_FILES))

.PHONY: all clean
all: $(BIN_FILES)

clean:
	rm -f $(BIN_FILES) $(DEPS)

bin:
	mkdir -p bin

$(BIN_FILES): bin/%: src/%.asm bin
	nasm -I src/ $(ASFLAGS) -MD $(@:%=%.d) -MT $@ -o $@ $<
	@chmod +x $@
	@ls -l $@

-include $(DEPS)
