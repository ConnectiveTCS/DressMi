import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/api/api_client.dart';
import '../../../core/constants/metadata_options.dart';
import '../../wardrobe/providers/wardrobe_provider.dart';

class _OutfitBuilderState {
  const _OutfitBuilderState({
    this.selectedTop,
    this.selectedBottom,
    this.selectedDress,
    this.mode = OutfitMode.topBottom,
  });

  final ClothingItem? selectedTop;
  final ClothingItem? selectedBottom;
  final ClothingItem? selectedDress;
  final OutfitMode mode;

  bool get isValid => mode == OutfitMode.dress
      ? selectedDress != null
      : selectedTop != null && selectedBottom != null;

  _OutfitBuilderState copyWith({
    ClothingItem? selectedTop,
    ClothingItem? selectedBottom,
    ClothingItem? selectedDress,
    OutfitMode? mode,
  }) {
    return _OutfitBuilderState(
      selectedTop: mode == OutfitMode.dress ? null : (selectedTop ?? this.selectedTop),
      selectedBottom: mode == OutfitMode.dress ? null : (selectedBottom ?? this.selectedBottom),
      selectedDress: mode == OutfitMode.topBottom ? null : (selectedDress ?? this.selectedDress),
      mode: mode ?? this.mode,
    );
  }
}

enum OutfitMode { topBottom, dress }

class OutfitBuilderScreen extends ConsumerStatefulWidget {
  const OutfitBuilderScreen({super.key});

  @override
  ConsumerState<OutfitBuilderScreen> createState() => _OutfitBuilderScreenState();
}

class _OutfitBuilderScreenState extends ConsumerState<OutfitBuilderScreen> {
  _OutfitBuilderState _state = const _OutfitBuilderState();

  void _setMode(OutfitMode mode) => setState(() { _state = _state.copyWith(mode: mode); });
  void _setTop(ClothingItem? item) => setState(() { _state = _state.copyWith(selectedTop: item); });
  void _setBottom(ClothingItem? item) => setState(() { _state = _state.copyWith(selectedBottom: item); });
  void _setDress(ClothingItem? item) => setState(() { _state = _state.copyWith(selectedDress: item); });

  Future<void> _generateTryOn() async {
    // TODO: call /api/generation/start/ and navigate to tryon screen
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Generating try-on preview...')),
    );
  }

  @override
  Widget build(BuildContext context) {
    final wardrobeAsync = ref.watch(wardrobeProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('Outfit Builder')),
      body: wardrobeAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('Error: $e')),
        data: (items) => Column(
          children: [
            // Mode selector (OCR2: dress or OCR1: top+bottom)
            Padding(
              padding: const EdgeInsets.all(16),
              child: SegmentedButton<OutfitMode>(
                segments: const [
                  ButtonSegment(value: OutfitMode.topBottom, label: Text('Top + Bottom'), icon: Icon(Icons.style)),
                  ButtonSegment(value: OutfitMode.dress, label: Text('Dress'), icon: Icon(Icons.checkroom)),
                ],
                selected: {_state.mode},
                onSelectionChanged: (s) => _setMode(s.first),
              ),
            ),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  if (_state.mode == OutfitMode.topBottom) ...[
                    _ItemSelector(
                      label: 'Select Top',
                      items: items.where((i) => i.category == 'top').toList(),
                      selected: _state.selectedTop,
                      onSelected: _setTop,
                    ),
                    const SizedBox(height: 16),
                    _ItemSelector(
                      label: 'Select Bottom',
                      items: items.where((i) => i.category == 'bottom').toList(),
                      selected: _state.selectedBottom,
                      onSelected: _setBottom,
                    ),
                  ] else
                    _ItemSelector(
                      label: 'Select Dress',
                      items: items.where((i) => i.category == 'dress').toList(),
                      selected: _state.selectedDress,
                      onSelected: _setDress,
                    ),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(16),
              child: FilledButton.icon(
                icon: const Icon(Icons.auto_awesome),
                label: const Text('Generate Try-On'),
                onPressed: _state.isValid ? _generateTryOn : null,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _ItemSelector extends StatelessWidget {
  const _ItemSelector({
    required this.label,
    required this.items,
    required this.selected,
    required this.onSelected,
  });

  final String label;
  final List<ClothingItem> items;
  final ClothingItem? selected;
  final ValueChanged<ClothingItem?> onSelected;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(label, style: Theme.of(context).textTheme.titleMedium),
        const SizedBox(height: 8),
        if (items.isEmpty)
          Text('No ${label.toLowerCase()} items in your wardrobe.', style: const TextStyle(color: Colors.grey))
        else
          Wrap(
            spacing: 8,
            runSpacing: 4,
            children: items.map((item) => ChoiceChip(
              label: Text(item.colour.isEmpty ? item.category : item.colour),
              selected: selected?.id == item.id,
              onSelected: (v) => onSelected(v ? item : null),
            )).toList(),
          ),
      ],
    );
  }
}
