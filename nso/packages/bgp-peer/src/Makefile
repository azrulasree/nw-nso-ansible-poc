all: fxs

include $(NCS_DIR)/src/ncs/build/include.ncs.mk

YANG = $(wildcard yang/*.yang)
FXS  = $(YANG:yang/%.yang=../load-dir/%.fxs)

fxs: ../load-dir $(FXS)

../load-dir:
	mkdir -p ../load-dir

../load-dir/%.fxs: yang/%.yang
	$(NCSC) `ls $*-ann.yang > /dev/null 2>&1 && echo "-a $*-ann.yang"` \
	  -c -o $@ $<

clean:
	rm -rf ../load-dir
