"""Inventory asset metadata without changing the user's source projects."""
import json
import pathlib
import unreal

registry = unreal.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
root = AR_REQUEST.get('asset_root', '/Game')
if not root.startswith(('/Game', '/MetaHumanCharacter', '/Niagara')):
    raise ValueError('Inventory root must be a mounted project, MetaHuman or Niagara path.')
assets = registry.get_assets_by_path(root, recursive=True)
AR_RESULT = {'asset_root': root, 'count': len(assets), 'assets': [
    {'path': str(asset.package_name), 'name': str(asset.asset_name),
     'class': str(asset.asset_class_path.asset_name)} for asset in assets
]}
destination = pathlib.Path(unreal.Paths.project_saved_dir()) / 'Inventory'
destination.mkdir(parents=True, exist_ok=True)
(destination / 'assets.json').write_text(json.dumps(AR_RESULT, indent=2), encoding='utf-8')
