'use strict';
'require form';
'require view';

return view.extend({
	render() {
		const m = new form.Map('ota', _('OTA Configuration'),
			_('This build upgrades from GitHub Releases of the trimmed fork (not official koolcenter images).'));

		let s = m.section(form.NamedSection, 'network', 'global', _('Network'));
		s.anonymous = true;
		s.option(form.Flag, 'ipv4', _('IPv4 only'), _('Use IPv4 network for OTA operations'));

		s = m.section(form.NamedSection, 'github', 'github', _('GitHub Release source'));
		s.anonymous = true;
		let o = s.option(form.Value, 'owner', _('Owner'));
		o.default = 'xcy960815';

		o = s.option(form.Value, 'repo', _('Repository'));
		o.default = 'istoreos';

		o = s.option(form.Value, 'asset_suffix', _('Asset name suffix'),
			_('Default: squashfs-combined-efi.img.gz (GPT/EFI). Use squashfs-combined.img.gz for legacy MBR if needed.'));
		o.placeholder = 'squashfs-combined-efi.img.gz';

		return m.render();
	}
});
