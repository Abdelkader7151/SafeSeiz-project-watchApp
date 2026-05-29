import 'package:flutter/material.dart';
import 'home_dashboard.dart';
import 'medical_details.dart';

class HomePage extends StatelessWidget {
  const HomePage({super.key});

  static const Color _brand = Color(0xFF3A3EC9);
  static const Color _bg = Color(0xFFF3F4FA);
  static const Color _cardTint = Color(0xFFF2F3F9);
  static const Color _text = Color(0xFF1E2332);
  static const Color _muted = Color(0xFFB3B7C4);

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: _bg,
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.fromLTRB(20, 10, 20, 14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'April 2026',
                      style: TextStyle(
                        fontSize: 11,
                        color: Color(0xFF9FA4B2),
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Row(
                      children: [
                        const Expanded(
                          child: Text(
                            'Summary',
                            style: TextStyle(
                              fontSize: 34,
                              height: 1.0,
                              fontWeight: FontWeight.w800,
                              color: _brand,
                            ),
                          ),
                        ),
                        IconButton(
                          onPressed: () {},
                          icon: const Icon(
                            Icons.more_horiz_rounded,
                            color: Color(0xFF9095A4),
                            size: 20,
                          ),
                          visualDensity: VisualDensity.compact,
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    _buildRangeTabs(),
                    const SizedBox(height: 14),
                    _buildMetricRow(),
                    const SizedBox(height: 12),
                    _buildFrequencyCard(),
                    const SizedBox(height: 12),
                    _buildRecentEventsCard(),
                    const SizedBox(height: 14),
                    SizedBox(
                      width: double.infinity,
                      height: 52,
                      child: OutlinedButton(
                        style: OutlinedButton.styleFrom(
                          side: const BorderSide(color: _brand, width: 2),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(14),
                          ),
                        ),
                        onPressed: () {},
                        child: const Text(
                          'Export report',
                          style: TextStyle(
                            color: _brand,
                            fontSize: 19,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            _buildBottomNav(context),
          ],
        ),
      ),
    );
  }

  Widget _buildRangeTabs() {
    return Container(
      width: 138,
      height: 32,
      padding: const EdgeInsets.all(3),
      decoration: BoxDecoration(
        color: const Color(0xFFE9EBF5),
        borderRadius: BorderRadius.circular(16),
      ),
      child: Row(
        children: [
          Expanded(
            child: Container(
              decoration: BoxDecoration(
                color: _brand,
                borderRadius: BorderRadius.circular(13),
              ),
              alignment: Alignment.center,
              child: const Text(
                'Week',
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 12,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ),
          const Expanded(
            child: Center(
              child: Text(
                'Month',
                style: TextStyle(
                  color: Color(0xFF8A90A2),
                  fontSize: 12,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMetricRow() {
    return Row(
      children: const [
        Expanded(
          child: _MetricCard(title: 'Total', value: '3', subtitle: 'this week'),
        ),
        SizedBox(width: 8),
        Expanded(
          child: _MetricCard(
            title: 'Avg',
            value: '1.4m',
            subtitle: 'per event',
          ),
        ),
        SizedBox(width: 8),
        Expanded(
          child: _MetricCard(
            title: 'Last\nseizure',
            value: '3',
            subtitle: 'days ago',
          ),
        ),
      ],
    );
  }

  Widget _buildFrequencyCard() {
    const labels = ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'];
    const values = [0.00, 0.38, 0.00, 0.00, 0.74, 0.00];

    return Container(
      padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
      decoration: BoxDecoration(
        color: _cardTint,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: const [
              Text(
                'Seizure frequency',
                style: TextStyle(
                  color: _brand,
                  fontSize: 15,
                  fontWeight: FontWeight.w700,
                ),
              ),
              Spacer(),
              Text(
                'Past 7 days',
                style: TextStyle(
                  color: Color(0xFFC2C6D2),
                  fontSize: 12,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
          const SizedBox(height: 13),
          SizedBox(
            height: 98,
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                for (int i = 0; i < labels.length; i++)
                  SizedBox(
                    width: 30,
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.end,
                      children: [
                        Container(
                          width: 15,
                          height: 70 * values[i],
                          decoration: BoxDecoration(
                            color: _brand,
                            borderRadius: BorderRadius.circular(6),
                          ),
                        ),
                        const SizedBox(height: 7),
                        Text(
                          labels[i],
                          style: const TextStyle(
                            color: _muted,
                            fontSize: 11,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ],
                    ),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildRecentEventsCard() {
    return Container(
      padding: const EdgeInsets.fromLTRB(14, 12, 14, 4),
      decoration: BoxDecoration(
        color: _cardTint,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        children: const [
          Row(
            children: [
              Text(
                'Recent events',
                style: TextStyle(
                  color: _brand,
                  fontSize: 15,
                  fontWeight: FontWeight.w700,
                ),
              ),
              Spacer(),
              Text(
                'See all  ->',
                style: TextStyle(
                  color: _brand,
                  fontSize: 12,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
          SizedBox(height: 8),
          _EventTile(
            title: 'Tonic-clonic',
            detail: '2 min - Sleep deprivation',
            date: 'Apr 11',
          ),
          _EventTile(
            title: 'Tonic-clonic',
            detail: '1.5 min - Unknown',
            date: 'Apr 11',
          ),
          _EventTile(
            title: 'Focal',
            detail: '1 min - Stress',
            date: 'Apr 8',
            showDivider: false,
          ),
        ],
      ),
    );
  }

  Widget _buildBottomNav(BuildContext context) {
    return Container(
      padding: const EdgeInsets.fromLTRB(12, 8, 12, 10),
      decoration: const BoxDecoration(
        color: Colors.white,
        border: Border(top: BorderSide(color: Color(0xFFE7E8EF))),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          _NavItem(
            icon: Icons.home_outlined,
            label: 'Home',
            active: false,
            onTap: () {
              Navigator.of(context).pushReplacement(
                MaterialPageRoute(
                  builder: (context) => const HomeDashboardPage(),
                ),
              );
            },
          ),
          _NavItem(
            icon: Icons.assignment_outlined,
            label: 'Summary',
            active: true,
            onTap: () {},
          ),
          _NavItem(
            icon: Icons.medication_outlined,
            label: 'Medication',
            active: false,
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
}

class _MetricCard extends StatelessWidget {
  const _MetricCard({
    required this.title,
    required this.value,
    required this.subtitle,
  });

  final String title;
  final String value;
  final String subtitle;

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 95,
      padding: const EdgeInsets.fromLTRB(10, 8, 10, 8),
      decoration: BoxDecoration(
        color: const Color(0xFFE0E3F0),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: const TextStyle(
              color: Color(0xFF8D93A5),
              fontSize: 11,
              fontWeight: FontWeight.w700,
              height: 1.0,
            ),
          ),
          const Spacer(),
          Text(
            value,
            style: const TextStyle(
              color: HomePage._brand,
              fontSize: 34,
              fontWeight: FontWeight.w800,
              height: 1.0,
            ),
          ),
          const SizedBox(height: 2),
          Text(
            subtitle,
            style: const TextStyle(
              color: Color(0xFFA2A7B7),
              fontSize: 10,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}

class _EventTile extends StatelessWidget {
  const _EventTile({
    required this.title,
    required this.detail,
    required this.date,
    this.showDivider = true,
  });

  final String title;
  final String detail;
  final String date;
  final bool showDivider;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 10),
      decoration: BoxDecoration(
        border: showDivider
            ? const Border(bottom: BorderSide(color: Color(0xFFE8EAF2)))
            : null,
      ),
      child: Row(
        children: [
          const Padding(
            padding: EdgeInsets.only(top: 1),
            child: Icon(Icons.circle, size: 8, color: HomePage._brand),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    color: HomePage._text,
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 1),
                Text(
                  detail,
                  style: const TextStyle(
                    color: Color(0xFFA3A8B7),
                    fontSize: 11,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
          ),
          Text(
            date,
            style: const TextStyle(
              color: Color(0xFFA0A5B5),
              fontSize: 11,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}

class _NavItem extends StatelessWidget {
  const _NavItem({
    required this.icon,
    required this.label,
    required this.active,
    required this.onTap,
  });

  final IconData icon;
  final String label;
  final bool active;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final Color color = active ? HomePage._brand : const Color(0xFFC2C6D2);

    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(10),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 22, color: color),
            const SizedBox(height: 2),
            Text(
              label,
              style: TextStyle(
                color: color,
                fontSize: 11,
                fontWeight: active ? FontWeight.w700 : FontWeight.w600,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
