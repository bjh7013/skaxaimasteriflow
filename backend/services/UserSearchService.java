public Optional<User> findUserById(String userId) {
    Optional<User> user = userRepository.findById(userId);
    if (user.isEmpty()) {
        log.info("User with ID {} not found", userId);
    }
    return user;
}