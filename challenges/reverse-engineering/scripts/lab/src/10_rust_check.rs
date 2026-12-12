// Rust crackme. Rust binaries carry mangled names (_ZN...E / _R...), long panic/location strings and
// inlined iterator code; slice equality ends in a call to bcmp/memcmp.
use std::io::{self, Read, Write};

const SECRET: [u8; @N@] = [@ENC@];

fn expected() -> Vec<u8> {
    SECRET.iter().enumerate().map(|(i, b)| b.rotate_right(3) ^ (i as u8).wrapping_mul(13)).collect()
}

fn main() {
    print!("Flag: ");
    io::stdout().flush().unwrap();
    let mut s = String::new();
    io::stdin().read_to_string(&mut s).unwrap();
    let input = s.trim().as_bytes();
    if input.len() != SECRET.len() {
        println!("Wrong length.");
        return;
    }
    if input == expected().as_slice() { println!("Correct!"); } else { println!("Nope."); }
}
