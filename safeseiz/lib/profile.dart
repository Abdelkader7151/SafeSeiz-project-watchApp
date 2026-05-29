import 'package:flutter/material.dart';
import 'edit_medical_information.dart';
import 'home.dart';
import 'home_dashboard.dart';
import 'medical_details.dart';

class ProfilePage extends StatelessWidget {
  const ProfilePage({super.key});

  @override
  Widget build(BuildContext context) {
    const brandBlue = Color(0xFF3537C7);
    const bg = Color(0xFFF3F4FA);

    return Scaffold(
      backgroundColor: bg,
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.fromLTRB(18, 10, 18, 16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Center(
                      child: Text(
                        'Profile',
                        style: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.w600,
                          color: Color(0xFF7F8392),
                        ),
                      ),
                    ),
                    const SizedBox(height: 12),
                    _buildIdentityCard(brandBlue),
                    const SizedBox(height: 14),
                    _sectionTitle('Health Metrics'),
                    const SizedBox(height: 8),
                    _buildHealthMetrics(),
                    const SizedBox(height: 14),
                    _buildEmergencySection(),
                    const SizedBox(height: 14),
                    _sectionTitle('Medical Info'),
                    const SizedBox(height: 8),
                    _buildMedicalInfoCard(),
                    const SizedBox(height: 14),
                    _buildPrimaryButton(
                      context,
                      'Edit medical information',
                      brandBlue,
                    ),
                    const SizedBox(height: 10),
                    _buildOutlineButton('Export report', brandBlue),
                  ],
                ),
              ),
            ),
            _buildBottomNavigation(context),
          ],
        ),
      ),
    );
  }

  Widget _buildIdentityCard(Color brandBlue) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.fromLTRB(14, 12, 12, 12),
      decoration: BoxDecoration(
        color: brandBlue,
        borderRadius: BorderRadius.circular(18),
      ),
      child: Row(
        children: [
          Container(
            width: 42,
            height: 42,
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.22),
              shape: BoxShape.circle,
            ),
            alignment: Alignment.center,
            child: const Text(
              'S',
              style: TextStyle(
                color: Colors.white,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
          const SizedBox(width: 10),
          const Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Sara Ahmed',
                  style: TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w700,
                    fontSize: 22,
                  ),
                ),
                SizedBox(height: 2),
                Text(
                  'sara.ahmed@email.com',
                  style: TextStyle(
                    color: Color(0xFFDDE0FF),
                    fontSize: 12,
                    fontWeight: FontWeight.w500,
                  ),
                ),
                SizedBox(height: 2),
                Text(
                  'Born Jan 14, 1995 • Female',
                  style: TextStyle(
                    color: Color(0xFFC6CBFF),
                    fontSize: 11,
                    fontWeight: FontWeight.w500,
                  ),
                ),
              ],
            ),
          ),
          IconButton(
            onPressed: () {},
            splashRadius: 18,
            icon: const Icon(Icons.edit_outlined, color: Colors.white70),
          ),
        ],
      ),
    );
  }

  Widget _buildHealthMetrics() {
    return Row(
      children: const [
        Expanded(
          child: _MetricCard(label: 'Weight', value: '68 kg'),
        ),
        SizedBox(width: 8),
        Expanded(
          child: _MetricCard(label: 'Height', value: '165 cm'),
        ),
        SizedBox(width: 8),
        Expanded(
          child: _MetricCard(label: 'Blood', value: 'A+'),
        ),
      ],
    );
  }

  Widget _buildEmergencySection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            _sectionTitle('Emergency Contacts'),
            const Spacer(),
            IconButton(
              onPressed: () {},
              icon: const Icon(Icons.add, color: Color(0xFF7077BA), size: 20),
              splashRadius: 18,
              constraints: const BoxConstraints.tightFor(width: 28, height: 28),
              padding: EdgeInsets.zero,
            ),
          ],
        ),
        const SizedBox(height: 6),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
          decoration: BoxDecoration(
            color: Colors.white,
            borderRadius: BorderRadius.circular(14),
            border: Border.all(color: const Color(0xFFE4E6F0)),
          ),
          child: const Column(
            children: [
              _ContactRow(
                initial: 'A',
                name: 'Ahmed Khalil',
                details: 'Father • +20 100 000 0001',
                showDivider: true,
              ),
              _ContactRow(
                initial: 'N',
                name: 'Nour Khalil',
                details: 'Sister • +20 100 000 0002',
                showDivider: false,
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildMedicalInfoCard() {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: const Color(0xFFE4E6F0)),
      ),
      child: Column(
        children: const [
          _MedicalInfoRow(
            label: 'Seizure type',
            value: 'Focal',
            valueTag: 'Tonic-clonic',
            showDivider: true,
          ),
          _MedicalInfoRow(
            label: 'Diagnosed',
            value: 'Mar 2019',
            showDivider: true,
          ),
          _MedicalInfoRow(
            label: 'Frequency',
            value: '2× per month',
            showDivider: false,
          ),
        ],
      ),
    );
  }

  Widget _buildPrimaryButton(
    BuildContext context,
    String label,
    Color brandBlue,
  ) {
    return SizedBox(
      width: double.infinity,
      height: 48,
      child: ElevatedButton(
        onPressed: () {
          Navigator.of(context).push(
            MaterialPageRoute(
              builder: (context) => const EditMedicalInformationPage(),
            ),
          );
        },
        style: ElevatedButton.styleFrom(
          backgroundColor: brandBlue,
          foregroundColor: Colors.white,
          elevation: 0,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
        ),
        child: Text(
          label,
          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
        ),
      ),
    );
  }

  Widget _buildOutlineButton(String label, Color brandBlue) {
    return SizedBox(
      width: double.infinity,
      height: 48,
      child: OutlinedButton(
        onPressed: () {},
        style: OutlinedButton.styleFrom(
          foregroundColor: brandBlue,
          side: BorderSide(color: brandBlue, width: 1.2),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
        ),
        child: Text(
          label,
          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
        ),
      ),
    );
  }

  Widget _buildBottomNavigation(BuildContext context) {
    return Container(
      padding: const EdgeInsets.fromLTRB(14, 8, 14, 14),
      decoration: const BoxDecoration(
        color: Colors.white,
        border: Border(top: BorderSide(color: Color(0xFFE5E6EF))),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          _BottomNavItem(
            icon: Icons.home_outlined,
            label: 'Home',
            isActive: false,
            onTap: () {
              Navigator.of(context).pushReplacement(
                MaterialPageRoute(
                  builder: (context) => const HomeDashboardPage(),
                ),
              );
            },
          ),
          _BottomNavItem(
            icon: Icons.assignment_outlined,
            label: 'Summary',
            isActive: false,
            onTap: () {
              Navigator.of(context).pushReplacement(
                MaterialPageRoute(builder: (context) => const HomePage()),
              );
            },
          ),
          _BottomNavItem(
            icon: Icons.medication_outlined,
            label: 'Medication',
            isActive: false,
            onTap: () {
              Navigator.of(context).pushReplacement(
                MaterialPageRoute(
                  builder: (context) => const MedicalDetailsPage(),
                ),
              );
            },
          ),
        ],
      ),
    );
  }

  Widget _sectionTitle(String label) {
    return Text(
      label.toUpperCase(),
      style: const TextStyle(
        color: Color(0xFFAAAEBC),
        fontSize: 13,
        fontWeight: FontWeight.w800,
        letterSpacing: 0.8,
      ),
    );
  }
}

class _MetricCard extends StatelessWidget {
  const _MetricCard({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 8),
      decoration: BoxDecoration(
        color: const Color(0xFFE8EAF5),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            label,
            style: const TextStyle(
              color: Color(0xFF969CB1),
              fontSize: 11,
              fontWeight: FontWeight.w600,
            ),
          ),
          const SizedBox(height: 2),
          Text(
            value,
            style: const TextStyle(
              color: Color(0xFF3E46A9),
              fontSize: 24,
              fontWeight: FontWeight.w800,
            ),
          ),
        ],
      ),
    );
  }
}

class _ContactRow extends StatelessWidget {
  const _ContactRow({
    required this.initial,
    required this.name,
    required this.details,
    required this.showDivider,
  });

  final String initial;
  final String name;
  final String details;
  final bool showDivider;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 10),
      decoration: BoxDecoration(
        border: showDivider
            ? const Border(bottom: BorderSide(color: Color(0xFFE9EAF2)))
            : null,
      ),
      child: Row(
        children: [
          Container(
            width: 32,
            height: 32,
            alignment: Alignment.center,
            decoration: const BoxDecoration(
              color: Color(0xFFDBDDF4),
              shape: BoxShape.circle,
            ),
            child: Text(
              initial,
              style: const TextStyle(
                color: Color(0xFF3E46A9),
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  style: const TextStyle(
                    color: Color(0xFF2A2E3B),
                    fontWeight: FontWeight.w700,
                    fontSize: 15,
                  ),
                ),
                const SizedBox(height: 1),
                Text(
                  details,
                  style: const TextStyle(
                    color: Color(0xFFA3A7B5),
                    fontWeight: FontWeight.w600,
                    fontSize: 11,
                  ),
                ),
              ],
            ),
          ),
          const Icon(Icons.chevron_right, color: Color(0xFFC1C4D1), size: 20),
        ],
      ),
    );
  }
}

class _MedicalInfoRow extends StatelessWidget {
  const _MedicalInfoRow({
    required this.label,
    required this.value,
    required this.showDivider,
    this.valueTag,
  });

  final String label;
  final String value;
  final bool showDivider;
  final String? valueTag;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 10),
      decoration: BoxDecoration(
        border: showDivider
            ? const Border(bottom: BorderSide(color: Color(0xFFE9EAF2)))
            : null,
      ),
      child: Row(
        children: [
          Expanded(
            child: Text(
              label,
              style: const TextStyle(
                color: Color(0xFF8E93A4),
                fontWeight: FontWeight.w600,
                fontSize: 13,
              ),
            ),
          ),
          if (valueTag != null)
            Container(
              margin: const EdgeInsets.only(right: 8),
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
              decoration: BoxDecoration(
                color: const Color(0xFFEFF0FB),
                borderRadius: BorderRadius.circular(999),
              ),
              child: Text(
                value,
                style: const TextStyle(
                  color: Color(0xFF4E57B5),
                  fontWeight: FontWeight.w700,
                  fontSize: 12,
                ),
              ),
            ),
          if (valueTag != null)
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
              decoration: BoxDecoration(
                color: const Color(0xFFEFF0FB),
                borderRadius: BorderRadius.circular(999),
              ),
              child: Text(
                valueTag!,
                style: const TextStyle(
                  color: Color(0xFF4E57B5),
                  fontWeight: FontWeight.w700,
                  fontSize: 12,
                ),
              ),
            ),
          if (valueTag == null)
            Text(
              value,
              style: const TextStyle(
                color: Color(0xFF4E57B5),
                fontWeight: FontWeight.w800,
                fontSize: 14,
              ),
            ),
        ],
      ),
    );
  }
}

class _BottomNavItem extends StatelessWidget {
  const _BottomNavItem({
    required this.icon,
    required this.label,
    required this.isActive,
    required this.onTap,
  });

  final IconData icon;
  final String label;
  final bool isActive;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final color = isActive ? const Color(0xFF3537C7) : const Color(0xFFB6B8C3);
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(10),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const SizedBox(height: 2),
            Icon(icon, color: color, size: 22),
            const SizedBox(height: 2),
            Text(
              label,
              style: TextStyle(
                color: color,
                fontSize: 11,
                fontWeight: isActive ? FontWeight.w700 : FontWeight.w600,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
