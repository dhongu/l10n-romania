**No longer developed.** For a Romanian company, use `l10n_ro_partner_autocomplete`: it fills
the partner in from ANAF, for free and without an OpenAPI key, and does not depend on the OCA
`l10n_ro_partner_create_by_vat`, which this module needs. This module only receives fixes until
the databases that use it have switched.

This module adds the **OpenAPI** service to the *Get Partner's Data* window of a contact. It
looks the company up on openapi.ro by its VAT number, using your OpenAPI key, and writes the
company data on the contact. The name and the address already on the contact are replaced;
only an existing phone number is kept.
