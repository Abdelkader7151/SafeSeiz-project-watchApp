import 'package:flutter/material.dart';
import 'home.dart';

class MedicalInfoPage extends StatefulWidget {
  const MedicalInfoPage({super.key});

  @override
  State<MedicalInfoPage> createState() => _MedicalInfoPageState();
}

class _MedicalInfoPageState extends State<MedicalInfoPage> {
  final _monthController = TextEditingController();
  final _yearController = TextEditingController();
  bool _notDiagnosed = false;

  final Set<String> _selectedSeizureTypes = {'Focal', 'Tonic-clonic'};
  String _selectedFrequency = 'Monthly';

  static const _allSeizureTypes = [
    'Focal',
    'Tonic-clonic',
    'Absence',
    'Myoclonic',
    'Atonic',
    'Unknown',
  ];

  static const _allFrequencies = [
    'Daily',
    'Weekly',
    'Monthly',
    'Rarely',
    'Not sure',
  ];

  @override
  void dispose() {
    _monthController.dispose();
    _yearController.dispose();
    super.dispose();
  }

  void _completeSetup() {
    if (!_notDiagnosed &&
        (_monthController.text.trim().isEmpty ||
            _yearController.text.trim().isEmpty)) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please enter diagnosis month and year')),
      );
      return;
    }

    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(builder: (context) => const HomePage()),
      (route) => false,
    );
  }

  @override
  Widget build(BuildContext context) {
    const primaryBlue = Color(0xFF2D2DB8);
    const lighterBlue = Color(0xFF25148E);

    return Scaffold(
      backgroundColor: const Color(0xFFF9FAFD),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Center(
                child: Text(
                  'Medical info - step 3',
                  style: TextStyle(
                    color: Color(0xFFA9ADB9),
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
              const SizedBox(height: 10),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  const Text(
                    '9:41',
                    style: TextStyle(
                      color: Color(0xFF3A3E4D),
                      fontSize: 14,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  Row(
                    children: const [
                      Icon(
                        Icons.more_horiz,
                        color: Color(0xFF474C5D),
                        size: 18,
                      ),
                      SizedBox(width: 2),
                      Icon(
                        Icons.signal_cellular_alt,
                        color: Color(0xFF474C5D),
                        size: 14,
                      ),
                    ],
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Align(
                alignment: Alignment.centerLeft,
                child: InkWell(
                  onTap: () => Navigator.of(context).pop(),
                  borderRadius: BorderRadius.circular(24),
                  child: Container(
                    width: 40,
                    height: 40,
                    decoration: BoxDecoration(
                      color: primaryBlue.withOpacity(0.08),
                      shape: BoxShape.circle,
                    ),
                    child: const Icon(
                      Icons.arrow_back_ios_new_rounded,
                      size: 17,
                      color: primaryBlue,
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 20),
              const _MedicalStepIndicator(),
              const SizedBox(height: 18),
              const Text(
                'Medical information',
                style: TextStyle(
                  fontSize: 38,
                  fontWeight: FontWeight.w700,
                  color: primaryBlue,
                  height: 1.0,
                ),
              ),
              const SizedBox(height: 8),
              Text(
                'Step 3 of 3 - Almost done',
                style: TextStyle(
                  fontSize: 13,
                  color: lighterBlue.withOpacity(0.7),
                ),
              ),
              const SizedBox(height: 18),
              const Text(
                'Date of diagnosis',
                style: TextStyle(
                  fontSize: 14,
                  fontWeight: FontWeight.w600,
                  color: Color(0xFF4A4F5E),
                ),
              ),
              const SizedBox(height: 8),
              Row(
                children: [
                  Expanded(
                    child: _buildSmallField(
                      controller: _monthController,
                      hint: 'MM',
                      enabled: !_notDiagnosed,
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: _buildSmallField(
                      controller: _yearController,
                      hint: 'YYYY',
                      enabled: !_notDiagnosed,
                    ),
                  ),
                  const SizedBox(width: 8),
                  InkWell(
                    onTap: () {
                      setState(() {
                        _notDiagnosed = !_notDiagnosed;
                        if (_notDiagnosed) {
                          _monthController.clear();
                          _yearController.clear();
                        }
                      });
                    },
                    borderRadius: BorderRadius.circular(8),
                    child: Padding(
                      padding: const EdgeInsets.symmetric(vertical: 8),
                      child: Row(
                        children: [
                          Container(
                            width: 18,
                            height: 18,
                            decoration: BoxDecoration(
                              color: _notDiagnosed ? primaryBlue : Colors.white,
                              borderRadius: BorderRadius.circular(4),
                              border: Border.all(
                                color: _notDiagnosed
                                    ? primaryBlue
                                    : const Color(0xFFD0D4E0),
                              ),
                            ),
                            child: _notDiagnosed
                                ? const Icon(
                                    Icons.check_rounded,
                                    size: 14,
                                    color: Colors.white,
                                  )
                                : null,
                          ),
                          const SizedBox(width: 8),
                          const Text(
                            'Not diagnosed',
                            style: TextStyle(
                              fontSize: 13,
                              color: Color(0xFF6C7280),
                              fontWeight: FontWeight.w500,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 14),
              Row(
                children: const [
                  Text(
                    'Seizure type',
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                      color: Color(0xFF4A4F5E),
                    ),
                  ),
                  SizedBox(width: 4),
                  Text(
                    '(select all)',
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w500,
                      color: Color(0xFF9EA4B3),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: _allSeizureTypes.map((type) {
                  final selected = _selectedSeizureTypes.contains(type);
                  return _SelectionChip(
                    label: type,
                    selected: selected,
                    onTap: () {
                      setState(() {
                        if (selected) {
                          _selectedSeizureTypes.remove(type);
                        } else {
                          _selectedSeizureTypes.add(type);
                        }
                      });
                    },
                  );
                }).toList(),
              ),
              const SizedBox(height: 14),
              const Text(
                'Seizure frequency',
                style: TextStyle(
                  fontSize: 14,
                  fontWeight: FontWeight.w600,
                  color: Color(0xFF4A4F5E),
                ),
              ),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: _allFrequencies.map((frequency) {
                  return _SelectionChip(
                    label: frequency,
                    selected: _selectedFrequency == frequency,
                    onTap: () {
                      setState(() {
                        _selectedFrequency = frequency;
                      });
                    },
                  );
                }).toList(),
              ),
              const SizedBox(height: 20),
              SizedBox(
                height: 52,
                child: ElevatedButton(
                  onPressed: _completeSetup,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: primaryBlue,
                    foregroundColor: Colors.white,
                    elevation: 0,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(14),
                    ),
                  ),
                  child: const Text(
                    'Complete setup',
                    style: TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                      height: 1.0,
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 10),
              const Text(
                'You can update this anytime from your profile',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontSize: 11,
                  color: Color(0xFFA8ADBA),
                  fontWeight: FontWeight.w500,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSmallField({
    required TextEditingController controller,
    required String hint,
    required bool enabled,
  }) {
    return TextField(
      controller: controller,
      enabled: enabled,
      keyboardType: TextInputType.number,
      decoration: InputDecoration(
        hintText: hint,
        hintStyle: const TextStyle(
          color: Color(0xFFBEC3CF),
          fontSize: 15,
          fontWeight: FontWeight.w600,
        ),
        filled: true,
        fillColor: enabled ? Colors.white : const Color(0xFFF2F3F7),
        contentPadding: const EdgeInsets.symmetric(
          horizontal: 14,
          vertical: 12,
        ),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: const BorderSide(color: Color(0xFFD8DCEA)),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: const BorderSide(color: Color(0xFFD8DCEA)),
        ),
        focusedBorder: const OutlineInputBorder(
          borderRadius: BorderRadius.all(Radius.circular(14)),
          borderSide: BorderSide(color: Color(0xFF2D2DB8), width: 1.6),
        ),
        disabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: const BorderSide(color: Color(0xFFE2E5EE)),
        ),
      ),
    );
  }
}

class _MedicalStepIndicator extends StatelessWidget {
  const _MedicalStepIndicator();

  @override
  Widget build(BuildContext context) {
    const activeColor = Color(0xFF2D2DB8);
    const inactiveColor = Color(0xFF25148E);

    Widget node({
      required Widget child,
      bool active = false,
      bool completed = false,
    }) {
      final isFilled = active || completed;
      return Container(
        width: 30,
        height: 30,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          color: isFilled ? activeColor : inactiveColor.withOpacity(0.15),
          border: Border.all(
            color: isFilled ? activeColor : inactiveColor.withOpacity(0.35),
            width: 1,
          ),
        ),
        alignment: Alignment.center,
        child: child,
      );
    }

    Widget connector(bool filled) {
      return Expanded(
        child: Container(
          margin: const EdgeInsets.symmetric(horizontal: 8),
          height: 1.4,
          color: filled ? activeColor : inactiveColor.withOpacity(0.25),
        ),
      );
    }

    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _StepItem(
          node: node(
            completed: true,
            child: const Icon(
              Icons.check_rounded,
              color: Colors.white,
              size: 16,
            ),
          ),
          label: 'Account',
          isActive: false,
        ),
        connector(true),
        _StepItem(
          node: node(
            completed: true,
            child: const Icon(
              Icons.check_rounded,
              color: Colors.white,
              size: 16,
            ),
          ),
          label: 'Personal',
          isActive: false,
        ),
        connector(true),
        _StepItem(
          node: node(
            active: true,
            child: const Text(
              '3',
              style: TextStyle(
                fontSize: 13,
                fontWeight: FontWeight.w700,
                color: Colors.white,
              ),
            ),
          ),
          label: 'Medical',
          isActive: true,
        ),
      ],
    );
  }
}

class _StepItem extends StatelessWidget {
  const _StepItem({
    required this.node,
    required this.label,
    required this.isActive,
  });

  final Widget node;
  final String label;
  final bool isActive;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        node,
        const SizedBox(height: 6),
        Text(
          label,
          style: TextStyle(
            fontSize: 12,
            fontWeight: isActive ? FontWeight.w600 : FontWeight.w500,
            color: isActive ? const Color(0xFF2D2DB8) : const Color(0xFF9CA2B2),
          ),
        ),
      ],
    );
  }
}

class _SelectionChip extends StatelessWidget {
  const _SelectionChip({
    required this.label,
    required this.selected,
    required this.onTap,
  });

  final String label;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(999),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        decoration: BoxDecoration(
          color: selected ? const Color(0xFF2D2DB8) : const Color(0xFFECEEFA),
          borderRadius: BorderRadius.circular(999),
        ),
        child: Text(
          label,
          style: TextStyle(
            fontSize: 13,
            fontWeight: FontWeight.w600,
            color: selected ? Colors.white : const Color(0xFF5661B8),
          ),
        ),
      ),
    );
  }
}
