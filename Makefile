ASFLAGS := -f elf64
BINS := day1 day2
O_FILES := $(patsubst %,bin/%.o,$(BINS))
BIN_FILES := $(patsubst %,bin/%,$(BINS))
DEPS := $(patsubst %,%.d,$(O_FILES))

.PHONY: all clean
all: $(BIN_FILES)

clean:
	rm -f $(BIN_FILES) $(DEPS)

bin:
	mkdir -p bin

$(O_FILES): bin/%.o: src/%.asm | bin
	nasm -g -I src/ $(ASFLAGS) -MD $(@:%=%.d) -MT $@ -o $@ $<
	@ls -l $@

$(BIN_FILES): bin/%: bin/%.o | bin
	ld $(LDFLAGS) $< -o $@
	@ls -l $@

-include $(DEPS)
