use strict;
use warnings;
use Math::Prime::Util qw(is_prime prime_get_config);
use Time::HiRes qw(clock_gettime CLOCK_MONOTONIC CLOCK_PROCESS_CPUTIME_ID);

my ($count, $path) = @ARGV;
die "64-bit MPU XS is required\n" unless prime_get_config()->{xs} && prime_get_config()->{maxbits} == 64;
open my $f, '<:raw', $path or die "$path: $!";
local $/;
my $packed = <$f>;
die "unexpected corpus length" unless length($packed) == 9 * $count + 8192;
my @values = unpack('Q<*', substr($packed, 0, 8*$count));
my @truth = unpack('C*', substr($packed, 8*$count, $count));
my @warm = unpack('Q<*', substr($packed, 9*$count));
my @outputs = (0) x $count;
my $sink = 0;
$sink += is_prime($_) for @warm;
my $cpu = clock_gettime(CLOCK_PROCESS_CPUTIME_ID);
my $wall = clock_gettime(CLOCK_MONOTONIC);
for my $i (0 .. $#values) {
    $outputs[$i] = is_prime($values[$i]) ? 1 : 0;
}
my $wall_ns = int((clock_gettime(CLOCK_MONOTONIC) - $wall) * 1e9);
my $cpu_ns = int((clock_gettime(CLOCK_PROCESS_CPUTIME_ID) - $cpu) * 1e9);
my ($count_true, $errors) = (0, 0);
for my $i (0 .. $#values) {
    $count_true += $outputs[$i];
    if ($outputs[$i] != $truth[$i]) {
        warn "MPU mismatch at $i ($values[$i])\n" if $errors < 16;
        ++$errors;
    }
}
print join(',', $wall_ns, $cpu_ns, $count_true, $errors, $Math::Prime::Util::VERSION), "\n";
exit($errors != 0);
