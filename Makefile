# Everything below runs without a lab or an NSO install, except where noted.
ANSIBLE_DIR := ansible
OFFLINE     := -i inventory/offline.yml
CHANGE      ?= CHG-LAB-0042

.PHONY: help deps lint test demo clean nso-build

help:
	@echo "make deps   install Python tools and Ansible collections"
	@echo "make lint   yamllint, ansible-lint (production profile), playbook syntax, YANG + XML checks"
	@echo "make test   unit tests for parsers, compliance engine and NSO service helpers"
	@echo "make demo   run pre-check, post-check, compliance and backup against recorded lab output"
	@echo "make nso-build   compile the NSO packages (needs NSO: source ~/nso/ncsrc)"

deps:
	pip install -r requirements-dev.txt
	ansible-galaxy collection install -r $(ANSIBLE_DIR)/requirements.yml

lint:
	yamllint .
	cd $(ANSIBLE_DIR) && ansible-lint $(LINT_FLAGS)
	cd $(ANSIBLE_DIR) && for p in playbooks/*.yml; do ansible-playbook $(OFFLINE) --syntax-check $$p || exit 1; done
	$(MAKE) -C nso lint

test:
	python -m pytest -q tests

demo:
	cd $(ANSIBLE_DIR) && rm -rf reports/$(CHANGE)
	cd $(ANSIBLE_DIR) && ansible-playbook $(OFFLINE) playbooks/pre_post_check.yml -e phase=pre -e change_id=$(CHANGE)
	cd $(ANSIBLE_DIR) && ansible-playbook $(OFFLINE) playbooks/pre_post_check.yml -e phase=post -e change_id=$(CHANGE) \
		|| echo ">>> Post-check failed as expected: pe2-leaf1 link dropped during the change. See ansible/reports/$(CHANGE)/report.md"
	cd $(ANSIBLE_DIR) && ansible-playbook $(OFFLINE) playbooks/compliance.yml
	cd $(ANSIBLE_DIR) && ansible-playbook $(OFFLINE) playbooks/backup.yml
	@echo; echo "Reports: ansible/reports/   Backups: ansible/backups/"

nso-build:
	$(MAKE) -C nso all

clean:
	rm -rf $(ANSIBLE_DIR)/reports $(ANSIBLE_DIR)/backups .pytest_cache
